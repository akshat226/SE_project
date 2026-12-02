from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from sqlalchemy import func
import logging

from sqlalchemy.orm import joinedload
from app.extensions import db
from app.models import Event, Registration
from app.exceptions import (
    EventValidationError,
    EventNotFoundError,
    EventOperationError
)
from app.services import email_service

logger = logging.getLogger(__name__)
EVENT_CATEGORIES = ('Conference', 'Workshop', 'Seminar', 'Webinar', 'Hackathon', 'Competition', 'Cultural', 'Sports', 'Meetup', 'Other')


def check_venue_conflict(data, exclude_id=None):
    start = datetime.combine(data['event_date'], data['event_time'])
    end = datetime.combine(data['end_date'], data['end_time'])
    query = Event.query.filter(func.lower(Event.venue) == data['venue'].lower())
    if exclude_id is not None:
        query = query.filter(Event.event_id != exclude_id)
    for event in query.all():
        other_start = datetime.combine(event.event_date, event.event_time)
        other_end = datetime.combine(event.end_date, event.end_time) if event.end_date and event.end_time else other_start + timedelta(hours=1)
        if start < other_end and other_start < end:
            raise EventValidationError('Venue is already booked during this time.')



def validate_event_data(data):
    title = data.get("title", "").strip()
    event_type = data.get("event_type", "").strip()
    description = data.get("description", "").strip()
    venue = data.get("venue", "").strip()
    organizer = data.get("organizer", "").strip()
    capacity = data.get("capacity")
    event_date_str = data.get("event_date")
    event_time_str = data.get("event_time")

    if not all([
        title, event_type, venue, organizer,
        capacity, event_date_str, event_time_str
    ]):
        raise EventValidationError(
            "All required fields must be filled."
        )

    if len(title) > 150:
        raise EventValidationError(
            "Title cannot exceed 150 characters."
        )

    if len(description) > 500:
        raise EventValidationError(
            "Description cannot exceed 500 characters."
        )

    try:
        capacity = int(capacity)
    except (ValueError, TypeError):
        raise EventValidationError(
            "Capacity must be a valid integer."
        )

    if capacity <= 0:
        raise EventValidationError(
            "Capacity must be greater than 0."
        )

    try:
        event_date = datetime.strptime(
            event_date_str, "%Y-%m-%d"
        ).date()
    except (ValueError, TypeError):
        raise EventValidationError("Invalid date format.")

    try:
        event_time = datetime.strptime(
            event_time_str, "%H:%M"
        ).time()
    except (ValueError, TypeError):
        try:
            event_time = datetime.strptime(
                event_time_str, "%H:%M:%S"
            ).time()
        except (ValueError, TypeError):
            raise EventValidationError("Invalid time format.")

    if datetime.combine(event_date, event_time) <= datetime.now():
        raise EventValidationError(
            "Event date cannot be in the past."
        )

    if event_type not in EVENT_CATEGORIES:
        raise EventValidationError('Select a valid event category.')
    if len(venue) > 100 or len(organizer) > 100:
        raise EventValidationError('Venue and organiser must not exceed 100 characters.')
    start = datetime.combine(event_date, event_time)
    try:
        end = datetime.fromisoformat(data['end_date'] + 'T' + data['end_time'])
        deadline = datetime.fromisoformat(data['registration_deadline'])
        fee = Decimal(str(data.get('fee', '0')))
        if not fee.is_finite() or fee < 0 or fee > Decimal('99999999.99') or fee != fee.quantize(Decimal('0.01')):
            raise ValueError()
        if end.tzinfo or deadline.tzinfo:
            raise ValueError()
    except (KeyError, ValueError, TypeError, InvalidOperation):
        raise EventValidationError('Provide valid end date, time, deadline and fee.')
    if end <= start:
        raise EventValidationError('Event end must be after its start.')
    if deadline > start:
        raise EventValidationError('Registration deadline cannot be after event start.')
    if deadline <= datetime.now():
        raise EventValidationError('Registration deadline must be in the future.')
    return {
        'end_date': end.date(), 'end_time': end.time(),
        'registration_deadline': deadline, 'fee': fee,
        "event_name": title,
        "event_type": event_type,
        "description": description,
        "venue": venue,
        "organizer": organizer,
        "capacity": capacity,
        "event_date": event_date,
        "event_time": event_time
    }


def list_events(search=None, venue=None, organizer=None, date_str=None, category=None):
    query = Event.query
    if category:
        query = query.filter(Event.event_type == category)

    if search:
        query = query.filter(
            Event.event_name.ilike(f"%{search}%")
        )

    if venue:
        query = query.filter(
            Event.venue.ilike(f"%{venue}%")
        )

    if organizer:
        query = query.filter(
            Event.organizer.ilike(f"%{organizer}%")
        )

    if date_str:
        try:
            filter_date = datetime.strptime(
                date_str, "%Y-%m-%d"
            ).date()

            query = query.filter(
                Event.event_date == filter_date
            )

        except ValueError:
            pass

    return query.order_by(
        Event.event_date.asc(),
        Event.event_time.asc()
    ).all()


def get_event_by_id(event_id):
    event = db.session.get(Event, event_id)

    if not event:
        raise EventNotFoundError(
            f"Event {event_id} not found."
        )

    return event


def get_event_details_context(event_id, current_user):
    event = get_event_by_id(event_id)

    registrations_count = Registration.query.filter_by(
        event_id=event_id,
        status="registered"
    ).count()

    available_seats = max(
        0, event.capacity - registrations_count
    )

    is_full = available_seats == 0

    is_past = datetime.combine(
        event.event_date, event.event_time
    ) <= datetime.now()

    is_past = is_past or (event.registration_deadline is not None and event.registration_deadline <= datetime.now())

    registration = None
    is_registered = False

    if current_user and current_user.is_authenticated:
        registration = Registration.query.filter_by(
            user_id=current_user.user_id,
            event_id=event_id,
            status="registered"
        ).first()

        is_registered = registration is not None

    return {
        "event": event,
        "registrations_count": registrations_count,
        "available_seats": available_seats,
        "is_full": is_full,
        "is_past": is_past,
        "is_registered": is_registered,
        "registration": registration
    }


def create_event(data, organiser_id=None):
    valid_data = validate_event_data(data)

    check_venue_conflict(valid_data)

    new_event = Event(
        **valid_data,
        organiser_id=organiser_id
    )

    try:
        db.session.add(new_event)
        db.session.commit()

        return new_event

    except Exception as e:
        db.session.rollback()

        raise EventOperationError(
            "An error occurred while creating the event."
        ) from e


def update_event(event_id, data):
    event = get_event_by_id(event_id)
    valid_data = validate_event_data(data)
    check_venue_conflict(valid_data, event_id)

    registrations_count = Registration.query.filter_by(
        event_id=event_id,
        status="registered"
    ).count()

    if valid_data["capacity"] < registrations_count:
        raise EventValidationError(
            "Capacity cannot be less than existing registrations."
        )

    changed_fields = {}
    old_venue = event.venue

    venue_changed = event.venue != valid_data["venue"]

    if venue_changed:
        changed_fields["venue"] = {
            "old": event.venue,
            "new": valid_data["venue"]
        }

    if event.event_date != valid_data["event_date"]:
        changed_fields["date"] = {
            "old": event.event_date.strftime("%B %d, %Y"),
            "new": valid_data["event_date"].strftime("%B %d, %Y")
        }

    if event.event_time != valid_data["event_time"]:
        changed_fields["time"] = {
            "old": event.event_time.strftime("%H:%M"),
            "new": valid_data["event_time"].strftime("%H:%M")
        }

    for key, value in valid_data.items():
        setattr(event, key, value)

    try:
        db.session.commit()

    except Exception as e:
        db.session.rollback()

        raise EventOperationError(
            "An error occurred while updating the event."
        ) from e

    try:
        if changed_fields:
            registrations = Registration.query.filter_by(
                event_id=event_id,
                status="registered"
            ).options(
                joinedload(Registration.user)
            ).all()

            for reg in registrations:
                if venue_changed and len(changed_fields) == 1:
                    email_service.send_venue_change_notification(
                        reg.user, event, old_venue, event.venue
                    )
                else:
                    email_service.send_event_update_notification(
                        reg.user, event, changed_fields
                    )

    except Exception as e:
        logger.exception(
            f"Failed email operations for event {event_id}: {e}"
        )

    return event


def delete_event(event_id):
    event = get_event_by_id(event_id)

    if Registration.query.filter_by(event_id=event_id).first():
        raise EventOperationError(
            "Cannot delete an event with registration records."
        )

    try:
        db.session.delete(event)
        db.session.commit()

    except Exception as e:
        db.session.rollback()

        raise EventOperationError(
            "An error occurred while deleting the event."
        ) from e


def get_event_participants(event_id):
    event = get_event_by_id(event_id)

    registrations = Registration.query.filter_by(
        event_id=event_id
    ).options(
        joinedload(Registration.user)
    ).order_by(
        Registration.registration_date.desc()
    ).all()

    return event, registrations
