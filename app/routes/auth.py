
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User, AdminRequest
from app.extensions import db
from app.constants import ROLE_USER, ROLE_ORGANISER
from urllib.parse import urlsplit
import re

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("events.list_events"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        account_type = request.form.get("account_type", ROLE_USER).strip().lower()



        if not all([full_name, username, email, password, confirm_password]):
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.register"))

        if account_type not in [ROLE_USER, ROLE_ORGANISER]:
            flash("Invalid account type selected.", "danger")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "danger")
            return redirect(url_for("auth.register"))

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Invalid email format.", "danger")
            return redirect(url_for("auth.register"))

        reserved_usernames = [
            "admin", "administrator", "root", "developer"
        ]

        if username.lower() in reserved_usernames:
            flash("Username is reserved.", "danger")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()

        if existing_user:
            if existing_user.username == username:
                flash("Username already exists.", "danger")
            else:
                flash("Email already exists.", "danger")

            return redirect(url_for("auth.register"))

        new_user = User(
            full_name=full_name,
            username=username,
            email=email,
            role=ROLE_USER,
            is_active=True
        )

        new_user.set_password(password)

        try:
            db.session.add(new_user)
            db.session.flush()

            if account_type == ROLE_ORGANISER:
                organiser_request = AdminRequest(
                    user_id=new_user.user_id,
                    status="pending"
                )

                db.session.add(organiser_request)

            db.session.commit()

            if account_type == ROLE_ORGANISER:
                flash(
                    "Account created successfully. Your Organiser access request is pending approval.",
                    "info"
                )
            else:
                flash("Registration successful. Please log in.", "success")

            return redirect(url_for("auth.login"))

        except Exception:
            db.session.rollback()
            flash(
                "An error occurred during registration. Please try again.",
                "danger"
            )

            return redirect(url_for("auth.register"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("events.list_events"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")

        if not identifier or not password:
            flash("Both fields are required.", "danger")
            return redirect(url_for("auth.login"))

        if "@" in identifier:
            identifier = identifier.lower()

        user = User.query.filter(
            (User.email == identifier) | (User.username == identifier)
        ).first()

        if user and user.check_password(password):

            if not user.is_active:
                flash("Account is inactive.", "danger")
                return redirect(url_for("auth.login"))

            login_user(user)
            flash("Login successful.", "success")

            next_page = request.args.get("next", "")

            try:
                parsed_url = urlsplit(next_page)

                if (
                    next_page.startswith("/")
                    and not next_page.startswith("//")
                    and "\\" not in next_page
                    and not parsed_url.scheme
                    and not parsed_url.netloc
                ):
                    return redirect(next_page)

            except ValueError:
                pass

            return redirect(url_for("events.list_events"))

        else:
            flash("Invalid username/email or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
