from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.exceptions import abort

from app.decorators import organiser_required
from app.models import Event
from app.services import event_service
from app.exceptions import (
    EventValidationError,
    EventNotFoundError,
    EventOperationError
)

events_bp = Blueprint("events", __name__)


def get_owned_event(event_id):
    try:
        event = event_service.get_event_by_id(event_id)
    except EventNotFoundError:
        abort(404)

    if not event.is_owned_by(current_user):
        abort(403)

    return event


@events_bp.route("/")
def list_events():
    search = request.args.get("search", "").strip()
    venue = request.args.get("venue", "").strip()
    organizer = request.args.get("organizer", "").strip()
    date_str = request.args.get("date", "").strip()

    selected_category = request.args.get("category", "").strip()
    filters = {key: value for key, value in {
        "search": search, "venue": venue, "organizer": organizer, "date": date_str
    }.items() if value}
    matching_events = event_service.list_events(search, venue, organizer, date_str)
    events = [event for event in matching_events
              if not selected_category or event.event_type == selected_category]
    styles = {
        "Conference": ("bi-mic", "#8054df"), "Workshop": ("bi-tools", "#087e99"),
        "Seminar": ("bi-easel", "#3479d9"), "Webinar": ("bi-camera-video", "#078c83"),
        "Hackathon": ("bi-code-slash", "#087e61"), "Competition": ("bi-trophy", "#a86a00"),
        "Cultural": ("bi-music-note-beamed", "#c43c87"), "Sports": ("bi-dribbble", "#d64444"),
        "Meetup": ("bi-people", "#6259db"), "Other": ("bi-three-dots", "#64748b")
    }
    event_types = [{"name": name, "icon": styles[name][0], "color": styles[name][1]}
                   for name in event_service.EVENT_CATEGORIES]
    type_counts = dict.fromkeys(event_service.EVENT_CATEGORIES, 0)
    for event in matching_events:
        if event.event_type in type_counts:
            type_counts[event.event_type] += 1
    return render_template("events.html", events=events,
                           categories=event_service.EVENT_CATEGORIES,
                           event_types=event_types, type_counts=type_counts,
                           total_events=len(matching_events), filters=filters,
                           selected_category=selected_category)


@events_bp.route("/<int:event_id>")
def view_event(event_id):
    try:
        context = event_service.get_event_details_context(
            event_id, current_user
        )

        return render_template("event_details.html", **context)

    except EventNotFoundError:
        abort(404)


@events_bp.route("/my-events")
@login_required
@organiser_required
def my_events():
    events = Event.query.filter_by(
        organiser_id=current_user.user_id
    ).order_by(
        Event.event_date.asc(),
        Event.event_time.asc()
    ).all()

    return render_template("my_events.html", events=events)


@events_bp.route("/create", methods=["GET", "POST"])
@login_required
@organiser_required
def create_event():
    if request.method == "POST":
        try:
            event_service.create_event(
                request.form,
                organiser_id=current_user.user_id
            )

            flash("Event Created Successfully", "success")
            return redirect(url_for("events.my_events"))

        except (EventValidationError, EventOperationError) as e:
            flash(str(e), "danger")
            return redirect(url_for("events.create_event"))

    return render_template("create_event.html", categories=event_service.EVENT_CATEGORIES)


@events_bp.route("/edit/<int:event_id>", methods=["GET", "POST"])
@login_required
@organiser_required
def edit_event(event_id):
    event = get_owned_event(event_id)

    if request.method == "POST":
        try:
            event_service.update_event(event_id, request.form)

            flash("Event Updated Successfully", "success")

            return redirect(
                url_for("events.view_event", event_id=event_id)
            )

        except (EventValidationError, EventOperationError) as e:
            flash(str(e), "danger")

            return redirect(
                url_for("events.edit_event", event_id=event_id)
            )

    return render_template("edit_event.html", event=event, categories=event_service.EVENT_CATEGORIES)


@events_bp.route("/delete/<int:event_id>", methods=["POST"])
@login_required
@organiser_required
def delete_event(event_id):
    get_owned_event(event_id)

    try:
        event_service.delete_event(event_id)
        flash("Event Deleted Successfully", "success")

    except EventNotFoundError:
        abort(404)

    except EventOperationError as e:
        flash(str(e), "danger")

    return redirect(url_for("events.my_events"))


@events_bp.route("/<int:event_id>/participants")
@login_required
@organiser_required
def participants(event_id):
    get_owned_event(event_id)

    try:
        event, registrations = event_service.get_event_participants(
            event_id
        )

        return render_template(
            "participants.html",
            event=event,
            registrations=registrations
        )

    except EventNotFoundError:
        abort(404)
