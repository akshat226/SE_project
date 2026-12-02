import pytest
from datetime import datetime, timedelta
from app.services.event_service import create_event, update_event, get_event_by_id, delete_event, list_events
from app.services.registration_service import register_user_for_event, cancel_registration
from app.exceptions import EventValidationError, EventNotFoundError, EventOperationError


from tests.helpers import details, event_data

@pytest.mark.parametrize('changes', [{}, {'capacity':'abc'}, {'capacity':0}, {'event_date':'invalid'}, {'event_time':'invalid'}, {'event_type':'invalid'}, {'end_time':'08:00'}, {'fee':'-1'}, {'fee':'NaN'}, {'registration_deadline':'2000-01-01T09:00'}])
def test_create_event_validation_errors(db, organiser_user, changes):
    with pytest.raises(EventValidationError):
        create_event(event_data(**changes) if changes else {}, organiser_user.user_id)


def test_update_event_validation_errors(test_event):
    with pytest.raises(EventValidationError):
        update_event(test_event.event_id, event_data(test_event, capacity=0))
    with pytest.raises(EventNotFoundError):
        update_event(9999, {})


def test_delete_nonexistent_event(db):
    with pytest.raises(EventNotFoundError):
        delete_event(9999)


def test_get_nonexistent_event(db):
    with pytest.raises(EventNotFoundError):
        get_event_by_id(9999)


def test_registration_validation_errors(regular_user, test_event):
    with pytest.raises(EventNotFoundError):
        register_user_for_event(9999, regular_user, details(regular_user))
    register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    with pytest.raises(EventOperationError, match='already registered'):
        register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    with pytest.raises(EventNotFoundError):
        cancel_registration(9999, regular_user)


def test_cancel_registration_unauthorized(regular_user, administrator_user, test_event):
    reg = register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    with pytest.raises(EventOperationError, match='Unauthorized'):
        cancel_registration(reg.registration_id, administrator_user)


def test_registration_service_edge_cases(db, regular_user, test_event):
    test_event.registration_deadline = datetime.now() - timedelta(minutes=1)
    db.session.commit()
    with pytest.raises(EventOperationError, match='deadline'):
        register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    test_event.registration_deadline = datetime.now() + timedelta(days=1)
    db.session.commit()
    reg = register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    cancel_registration(reg.registration_id, regular_user)
    with pytest.raises(EventOperationError, match='already cancelled'):
        cancel_registration(reg.registration_id, regular_user)
    again = register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    assert again.registration_id == reg.registration_id and again.status == 'registered'


def test_event_service_create(organiser_user):
    event = create_event(event_data(fee='150.50'), organiser_user.user_id)
    assert event.event_id and float(event.fee) == 150.50
    assert event in list_events(category='Workshop')


def test_registration_service_logic(regular_user, test_event):
    reg = register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    assert reg.status == 'registered'
    cancel_registration(reg.registration_id, regular_user)
    assert reg.status == 'cancelled'


def test_registration_capacity_logic(db, regular_user, test_event):
    from app.models import User
    other = User(full_name='Other User', username='other', email='other@test.com', role='user')
    other.set_password('password123')
    db.session.add(other)
    test_event.capacity = 1
    db.session.commit()
    register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    with pytest.raises(EventOperationError, match='full'):
        register_user_for_event(test_event.event_id, other, details(other))


def test_venue_conflict(organiser_user, test_event):
    with pytest.raises(EventValidationError, match='booked'):
        create_event(event_data(test_event, title='Overlap'), organiser_user.user_id)
    event = create_event(event_data(test_event, title='Adjacent', event_time='12:00', end_time='14:00'), organiser_user.user_id)
    assert event.event_id
