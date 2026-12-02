from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from werkzeug.exceptions import abort

from app.services import registration_service
from app.exceptions import EventOperationError, EventNotFoundError
from app.models import Event, Registration
from app.extensions import db
from app.decorators import user_required


registrations_bp = Blueprint('registrations', __name__)


@registrations_bp.route('/')
@login_required
@user_required
def list_registrations():
    user_registrations = registration_service.list_user_registrations(
        current_user.user_id
    )

    return render_template(
        'my_registrations.html',
        registrations=user_registrations
    )


@registrations_bp.route('/register/<int:event_id>', methods=['GET', 'POST'])
@login_required
@user_required
def register(event_id):
    event = db.get_or_404(Event, event_id)

    if request.method == 'GET':
        return render_template('register_event.html', event=event, departments=registration_service.DEPARTMENTS, classes=registration_service.CLASSES)

    participant_details = {
        'participant_full_name': request.form.get(
            'participant_full_name', ''
        ).strip(),

        'participant_email': request.form.get(
            'participant_email', ''
        ).strip(),

        'participant_mobile': request.form.get(
            'participant_mobile', ''
        ).strip(),

        'participant_department': request.form.get(
            'participant_department', ''
        ).strip(),

        'participant_year_class': request.form.get(
            'participant_year_class', ''
        ).strip(),

        'additional_requirements': request.form.get(
            'additional_requirements', ''
        ).strip()
    }

    required_fields = [
        'participant_full_name',
        'participant_email',
        'participant_mobile',
        'participant_department',
        'participant_year_class'
    ]

    if any(not participant_details[field] for field in required_fields):
        flash('Please fill in all required fields.', 'warning')

        return render_template(
            'register_event.html',
            event=event, departments=registration_service.DEPARTMENTS, classes=registration_service.CLASSES
        )

    try:
        registration = registration_service.register_user_for_event(
            event_id,
            current_user,
            participant_details
        )

        flash('Registration successful!', 'success')

        return redirect(
            url_for('registrations.event_pass', registration_id=registration.registration_id)
        )

    except EventNotFoundError:
        abort(404)

    except EventOperationError as e:
        if "An error occurred" in str(e):
            flash(str(e), 'danger')
        else:
            flash(str(e), 'warning')

        return render_template(
            'register_event.html',
            event=event, departments=registration_service.DEPARTMENTS, classes=registration_service.CLASSES
        )


@registrations_bp.route('/cancel/<int:registration_id>', methods=['POST'])
@login_required
@user_required
def cancel_registration(registration_id):

    try:
        registration_service.cancel_registration(
            registration_id,
            current_user
        )

        flash('Registration cancelled successfully.', 'success')

    except EventNotFoundError:
        abort(404)

    except EventOperationError as e:
        if "Unauthorized" in str(e):
            abort(403)

        flash(str(e), 'warning')

    return redirect(
        url_for('registrations.list_registrations')
    )

@registrations_bp.route('/pass/<int:registration_id>')
@login_required
@user_required
def event_pass(registration_id):
    registration = db.get_or_404(Registration, registration_id)
    if registration.user_id != current_user.user_id:
        abort(403)
    if registration.status != 'registered':
        abort(404)
    return render_template('event_pass.html', reg=registration)
