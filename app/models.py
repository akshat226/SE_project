from datetime import datetime, timezone

def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db, login_manager
from app.constants import ROLE_ADMINISTRATOR, ROLE_ORGANISER, ROLE_USER


@login_manager.user_loader
def load_user(user_id):
    user = db.session.get(User, int(user_id))
    return user if user and user.is_active else None


class User(UserMixin, db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mobile = db.Column(db.String(20), nullable=True)
    department = db.Column(db.String(50), nullable=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_USER)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(
        db.DateTime, default=utc_now, onupdate=utc_now
    )

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

    def is_administrator(self):
        return self.role == ROLE_ADMINISTRATOR

    def is_organiser(self):
        return self.role == ROLE_ORGANISER

    def is_normal_user(self):
        return self.role == ROLE_USER

    registrations = db.relationship(
        "Registration", back_populates="user", lazy=True
    )

    organised_events = db.relationship(
        "Event", back_populates="owner", lazy=True
    )

    def get_id(self):
        return str(self.user_id)

    def __repr__(self):
        return f"<User {self.username}>"


class Event(db.Model):
    __tablename__ = "events"

    event_id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(150), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    event_date = db.Column(db.Date, nullable=False)
    event_time = db.Column(db.Time, nullable=False)
    end_date = db.Column(db.Date, nullable=True)
    end_time = db.Column(db.Time, nullable=True)
    registration_deadline = db.Column(db.DateTime, nullable=True)
    fee = db.Column(db.Numeric(10, 2), nullable=False, default=0)

    venue = db.Column(db.String(100), nullable=False)
    organizer = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)

    organiser_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=True,
        index=True
    )

    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(
        db.DateTime, default=utc_now, onupdate=utc_now
    )

    owner = db.relationship(
        "User", back_populates="organised_events"
    )

    registrations = db.relationship(
        "Registration", back_populates="event", lazy=True
    )

    def is_owned_by(self, user):
        return self.organiser_id == user.user_id

    def __repr__(self):
        return f"<Event {self.event_name}>"


class Registration(db.Model):
    __tablename__ = "registrations"

    registration_id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False
    )

    event_id = db.Column(
        db.Integer,
        db.ForeignKey("events.event_id", ondelete="CASCADE"),
        nullable=False
    )

    registration_date = db.Column(
        db.DateTime, default=utc_now
    )

    status = db.Column(
        db.String(20), nullable=False, default="registered"
    )

    participant_full_name = db.Column(db.String(100), nullable=True)
    participant_email = db.Column(db.String(120), nullable=True)
    participant_mobile = db.Column(db.String(20), nullable=True)
    participant_department = db.Column(db.String(100), nullable=True)
    participant_year_class = db.Column(db.String(50), nullable=True)
    additional_requirements = db.Column(db.Text, nullable=True)

    __table_args__ = (
        db.UniqueConstraint(
            "user_id", "event_id",
            name="uq_user_event_registration"
        ),
    )

    user = db.relationship(
        "User", back_populates="registrations"
    )

    event = db.relationship(
        "Event", back_populates="registrations"
    )

    def __repr__(self):
        return f"<Registration User:{self.user_id} Event:{self.event_id}>"


class AdminRequest(db.Model):
    __tablename__ = "admin_requests"

    request_id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False
    )

    status = db.Column(
        db.String(20), nullable=False, default="pending"
    )

    requested_at = db.Column(
        db.DateTime, default=utc_now, nullable=False
    )

    reviewed_at = db.Column(db.DateTime, nullable=True)

    reviewed_by = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=True
    )

    review_note = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<AdminRequest {self.request_id}: {self.status}>"
