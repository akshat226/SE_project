from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from app.models import User, Event, Registration, AdminRequest
from app.constants import ROLE_ADMINISTRATOR, ROLE_ORGANISER, ROLE_USER
from sqlalchemy import or_, and_
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    now = datetime.now()

    upcoming = or_(
        Event.event_date > now.date(),
        and_(
            Event.event_date == now.date(),
            Event.event_time > now.time()
        )
    )

    if not current_user.is_active:
        abort(403)

    if current_user.role == ROLE_ADMINISTRATOR:
        stats = {
            'total_users': User.query.filter_by(role=ROLE_USER).count(),
            'total_organisers': User.query.filter_by(role=ROLE_ORGANISER).count(),
            'total_events': Event.query.count(),
            'total_registrations': Registration.query.filter_by(
                status='registered'
            ).count(),
            'pending_requests': AdminRequest.query.filter_by(
                status='pending'
            ).count(),
            'upcoming_events': Event.query.filter(upcoming).count()
        }

    elif current_user.role == ROLE_ORGANISER:
        my_events = Event.query.filter_by(
            organiser_id=current_user.user_id
        )

        my_registrations = Registration.query.join(Event).filter(
            Event.organiser_id == current_user.user_id,
            Registration.status == 'registered'
        )

        stats = {
            'total_events': my_events.count(),
            'upcoming_events': my_events.filter(upcoming).count(),
            'total_registrations': my_registrations.count()
        }

    elif current_user.role == ROLE_USER:
        my_registrations = Registration.query.filter_by(
            user_id=current_user.user_id,
            status='registered'
        )

        stats = {
            'available_events': Event.query.filter(upcoming).count(),
            'total_registrations': my_registrations.count(),
            'upcoming_registrations': my_registrations.join(Event).filter(
                upcoming
            ).count()
        }

    else:
        abort(403)

    return render_template('dashboard.html', stats=stats)