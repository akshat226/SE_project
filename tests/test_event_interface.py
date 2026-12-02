
import pytest
from app.models import User


def login(client, user, password):
    client.post('/auth/login', data={
        'identifier': user.username,
        'password': password
    })


def test_owner_event_management_buttons(
    client, organiser_user, test_event
):
    login(client, organiser_user, 'organiserpass123')

    response = client.get(
        f'/events/{test_event.event_id}'
    )

    assert response.status_code == 200
    assert b'Edit Event' in response.data
    assert b'Delete Event' in response.data
    assert b'Participants' in response.data
    assert b'Register Now' not in response.data


def test_non_owner_event_management_buttons(
    client, organiser_user, second_event
):
    login(client, organiser_user, 'organiserpass123')

    response = client.get(
        f'/events/{second_event.event_id}'
    )

    assert response.status_code == 200
    assert b'Edit Event' not in response.data
    assert b'Delete Event' not in response.data
    assert b'Register Now' not in response.data
    assert b'admin-event-actions' not in response.data


def test_user_registration_button(
    client, regular_user, test_event
):
    login(client, regular_user, 'password123')

    response = client.get(
        f'/events/{test_event.event_id}'
    )

    assert response.status_code == 200
    assert b'Register Now' in response.data
    assert b'Edit Event' not in response.data
    assert b'Delete Event' not in response.data


def test_administrator_event_buttons(
    client, administrator_user, test_event
):
    login(client, administrator_user, 'administratorpass123')

    response = client.get(
        f'/events/{test_event.event_id}'
    )

    assert response.status_code == 200
    assert b'Registration Unavailable for Your Role' in response.data
    assert b'Register Now' not in response.data
    assert b'Edit Event' not in response.data
    assert b'Delete Event' not in response.data


def test_guest_registration_button(client, test_event):
    response = client.get(
        f'/events/{test_event.event_id}'
    )

    assert response.status_code == 200
    assert b'Login to Register' in response.data
    assert b'Register Now' not in response.data


def test_event_listing_ownership(
    client, organiser_user, test_event, second_event
):
    login(client, organiser_user, 'organiserpass123')

    response = client.get('/events/')

    assert response.status_code == 200
    assert b'Create New Event' in response.data

    own_edit = f'/events/edit/{test_event.event_id}'
    other_edit = f'/events/edit/{second_event.event_id}'

    own_delete = f'/events/delete/{test_event.event_id}'
    other_delete = f'/events/delete/{second_event.event_id}'

    assert own_edit.encode() in response.data
    assert own_delete.encode() in response.data

    assert other_edit.encode() not in response.data
    assert other_delete.encode() not in response.data


@pytest.mark.parametrize('legacy_role', ['admin', 'developer'])
def test_legacy_account_type_rejected(client, db, legacy_role):
    client.post('/auth/register', data={
        'full_name': 'Legacy Account',
        'username': 'legacy_account',
        'email': 'legacy@test.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'account_type': legacy_role
    })

    user = User.query.filter_by(
        username='legacy_account'
    ).first()

    assert user is None
