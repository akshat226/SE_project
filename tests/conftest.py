import pytest
from app import create_app
from app.extensions import db as _db
from app.models import User, Event
from app.constants import (
    ROLE_USER,
    ROLE_ORGANISER,
    ROLE_ADMINISTRATOR
)
from config import Config
from datetime import datetime, timedelta, time


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    LOGIN_DISABLED = False
    MAIL_BACKEND = 'locmem'


@pytest.fixture(scope='function')
def app():
    app = create_app(TestConfig)

    with app.app_context():
        yield app


@pytest.fixture(scope='function')
def db(app):
    _db.create_all()
    yield _db
    _db.session.remove()
    _db.drop_all()


@pytest.fixture(scope='function')
def client(app, db):
    return app.test_client()


def create_test_user(db, name, email, username, password, role):
    user = User(
        full_name=name,
        email=email,
        username=username,
        role=role,
        is_active=True
    )

    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return user


@pytest.fixture(scope='function')
def regular_user(db):
    return create_test_user(
        db,
        "Regular User",
        "user@test.com",
        "regular_user",
        "password123",
        ROLE_USER
    )


@pytest.fixture(scope='function')
def organiser_user(db):
    return create_test_user(
        db,
        "Organiser User",
        "organiser@test.com",
        "organiser_user",
        "organiserpass123",
        ROLE_ORGANISER
    )


@pytest.fixture(scope='function')
def second_organiser(db):
    return create_test_user(
        db,
        "Second Organiser",
        "organiser2@test.com",
        "organiser2",
        "organiserpass123",
        ROLE_ORGANISER
    )


@pytest.fixture(scope='function')
def administrator_user(db):
    return create_test_user(
        db,
        "Administrator User",
        "administrator@test.com",
        "administrator_user",
        "administratorpass123",
        ROLE_ADMINISTRATOR
    )


# Temporary fixture for remaining legacy tests
@pytest.fixture(scope='function')
def admin_user(db):
    return create_test_user(
        db,
        "Admin User",
        "admin@test.com",
        "admin_user",
        "adminpass123",
        "admin"
    )


@pytest.fixture(scope='function')
def test_event(db, organiser_user):
    event = Event(
        event_name="Test Event",
        event_type="Conference",
        description="A great test event",
        event_date=datetime.now().date() + timedelta(days=5),
        event_time=time(10, 0),
        end_date=datetime.now().date() + timedelta(days=5),
        end_time=time(12, 0),
        registration_deadline=datetime.combine(datetime.now().date() + timedelta(days=5), time(9, 0)),
        venue="Main Hall",
        organizer="Organiser Team",
        capacity=5,
        organiser_id=organiser_user.user_id
    )

    db.session.add(event)
    db.session.commit()

    return event


@pytest.fixture(scope='function')
def second_event(db, second_organiser):
    event = Event(
        event_name="Second Organiser Event",
        event_type="Workshop",
        description="Another test event",
        event_date=datetime.now().date() + timedelta(days=7),
        event_time=time(14, 0),
        end_date=datetime.now().date() + timedelta(days=7),
        end_time=time(16, 0),
        registration_deadline=datetime.combine(datetime.now().date() + timedelta(days=7), time(13, 0)),
        venue="Room 102",
        organizer="Second Organiser Team",
        capacity=20,
        organiser_id=second_organiser.user_id
    )

    db.session.add(event)
    db.session.commit()

    return event
