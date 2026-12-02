from datetime import datetime, timezone

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from app.extensions import db
from app.models import AdminRequest, User, Event, Registration
from app.decorators import administrator_required
from app.constants import ROLE_USER, ROLE_ORGANISER, ROLE_ADMINISTRATOR


developer_bp = Blueprint("developer", __name__)


@developer_bp.route("/admin-requests")
@login_required
@administrator_required
def admin_requests():
    requests = (
        db.session.query(AdminRequest, User)
        .join(User, AdminRequest.user_id == User.user_id)
        .order_by(AdminRequest.requested_at.desc())
        .all()
    )

    return render_template(
        "developer/admin_requests.html",
        requests=requests
    )


@developer_bp.route("/admin-requests/<int:request_id>/approve", methods=["POST"])
@login_required
@administrator_required
def approve_admin_request(request_id):
    admin_request = db.get_or_404(AdminRequest, request_id)

    if admin_request.status != "pending":
        flash("This request has already been reviewed.", "warning")
        return redirect(url_for("developer.admin_requests"))

    user = db.get_or_404(User, admin_request.user_id)

    if user.user_id == current_user.user_id:
        flash("You cannot approve your own request.", "danger")
        return redirect(url_for("developer.admin_requests"))

    if user.role != ROLE_USER or not user.is_active:
        flash("This account is not eligible for Organiser access.", "danger")
        return redirect(url_for("developer.admin_requests"))

    user.role = ROLE_ORGANISER
    admin_request.status = "approved"
    admin_request.reviewed_at = datetime.now(timezone.utc)
    admin_request.reviewed_by = current_user.user_id

    try:
        db.session.commit()
        flash("Organiser access approved successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to approve the request. Please try again.", "danger")

    return redirect(url_for("developer.admin_requests"))


@developer_bp.route("/admin-requests/<int:request_id>/reject", methods=["POST"])
@login_required
@administrator_required
def reject_admin_request(request_id):
    admin_request = db.get_or_404(AdminRequest, request_id)

    if admin_request.status != "pending":
        flash("This request has already been reviewed.", "warning")
        return redirect(url_for("developer.admin_requests"))

    admin_request.status = "rejected"
    admin_request.reviewed_at = datetime.now(timezone.utc)
    admin_request.reviewed_by = current_user.user_id

    try:
        db.session.commit()
        flash("Organiser access request rejected.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to reject the request. Please try again.", "danger")

    return redirect(url_for("developer.admin_requests"))


@developer_bp.route('/oversight')
@login_required
@administrator_required
def oversight():
    accounts = User.query.filter(User.role != ROLE_ADMINISTRATOR).order_by(User.username).all()
    events = Event.query.order_by(Event.event_date, Event.event_time).all()
    counts = dict(db.session.query(Registration.event_id, db.func.count(Registration.registration_id)).filter_by(status='registered').group_by(Registration.event_id).all())
    return render_template('developer/oversight.html', accounts=accounts, events=events, counts=counts)


@developer_bp.route('/accounts/<int:user_id>/toggle', methods=['POST'])
@login_required
@administrator_required
def toggle_account(user_id):
    user = db.get_or_404(User, user_id)
    if user.role not in (ROLE_USER, ROLE_ORGANISER) or user.user_id == current_user.user_id:
        from flask import abort
        abort(403)
    user.is_active = not user.is_active
    try:
        db.session.commit()
        flash('Account status updated successfully.', 'success')
    except Exception:
        db.session.rollback()
        flash('Unable to update account status.', 'danger')
    return redirect(url_for('developer.oversight'))
