from datetime import datetime, timezone
import logging
import re
from app.extensions import db
from app.models import Event, Registration
from app.exceptions import EventOperationError, EventNotFoundError
from app.services import email_service
from app.constants import ROLE_USER


logger = logging.getLogger(__name__)
DEPARTMENTS = ("MCA", "Computer Engineering", "IT", "EXTC", "Other")
CLASSES = ("First Year", "Second Year", "Third Year", "Fourth Year", "Other")


def verify_user_access(current_user):
    if current_user.role != ROLE_USER or not current_user.is_active:
        raise EventOperationError(
            "Unauthorized action. Only active User accounts can manage registrations."
        )


def list_user_registrations(user_id):
    return Registration.query.filter_by(
        user_id=user_id,
        status='registered'
    ).order_by(
        Registration.registration_date.desc()
    ).all()


def register_user_for_event(event_id, current_user, participant_details):

    verify_user_access(current_user)

    event = db.session.get(Event, event_id)

    if not event:
        raise EventNotFoundError("Event not found.")

    event_start = datetime.combine(
        event.event_date,
        event.event_time
    )

    if event_start <= datetime.now():
        raise EventOperationError(
            "Cannot register for past or already started events."
        )

    if event.registration_deadline and event.registration_deadline <= datetime.now():
        raise EventOperationError("Registration deadline has passed.")

    required_fields = [
        'participant_full_name',
        'participant_email',
        'participant_mobile',
        'participant_department',
        'participant_year_class'
    ]

    if any(
        not participant_details.get(field, '').strip()
        for field in required_fields
    ):
        raise EventOperationError(
            "Please fill in all required fields."
        )

    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", participant_details['participant_email'].strip()):
        raise EventOperationError("Enter a valid email address.")
    if not re.fullmatch(r"[6-9][0-9]{9}", participant_details['participant_mobile'].strip()):
        raise EventOperationError("Enter a valid 10-digit Indian mobile number.")
    if participant_details['participant_department'].strip() not in DEPARTMENTS or participant_details['participant_year_class'].strip() not in CLASSES:
        raise EventOperationError("Select a valid department and year.")
    for field, limit in zip(required_fields, (100, 120, 20, 100, 50)):
        if len(participant_details[field].strip()) > limit:
            raise EventOperationError("Participant details exceed the allowed length.")
    if len(participant_details.get('additional_requirements', '')) > 500:
        raise EventOperationError("Additional requirements cannot exceed 500 characters.")

    existing_reg = Registration.query.filter_by(
        user_id=current_user.user_id,
        event_id=event_id
    ).first()

    if existing_reg and existing_reg.status == 'registered':
        raise EventOperationError(
            "You are already registered for this event."
        )

    registrations_count = Registration.query.filter_by(
        event_id=event_id,
        status='registered'
    ).count()

    if registrations_count >= event.capacity:
        raise EventOperationError(
            "Sorry, this event is full."
        )

    if existing_reg and existing_reg.status == 'cancelled':
        registration = existing_reg
        registration.status = 'registered'

        registration.registration_date = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

    else:
        registration = Registration(
            user_id=current_user.user_id,
            event_id=event_id,
            status='registered'
        )

        db.session.add(registration)

    for field in required_fields:
        setattr(
            registration,
            field,
            participant_details[field].strip()
        )

    registration.additional_requirements = participant_details.get(
        'additional_requirements', ''
    ).strip()

    try:
        db.session.commit()

    except Exception as e:
        db.session.rollback()

        raise EventOperationError(
            "An error occurred during registration. Please try again."
        ) from e

    try:
        email_service.send_registration_confirmation(
            current_user,
            event
        )

    except Exception:
        logger.exception(
            "Confirmation email failed for event %s",
            event_id
        )

    return registration


def cancel_registration(registration_id, current_user):

    verify_user_access(current_user)

    registration = db.session.get(
        Registration,
        registration_id
    )

    if not registration:
        raise EventNotFoundError(
            "Registration not found."
        )

    if registration.user_id != current_user.user_id:
        raise EventOperationError(
            "Unauthorized action."
        )

    if registration.status == 'cancelled':
        raise EventOperationError(
            "Registration is already cancelled."
        )

    registration.status = 'cancelled'

    try:
        db.session.commit()
        return registration

    except Exception as e:
        db.session.rollback()

        raise EventOperationError(
            "An error occurred while cancelling. Please try again."
        ) from e
