
import pytest
from app.models import Registration


def login(client, user, password):
    client.post('/auth/login', data={
        'identifier': user.username,
        'password': password
    })


@pytest.mark.parametrize('fixture_name,password', [
    ('organiser_user', 'organiserpass123'),
    ('administrator_user', 'administratorpass123')
])
def test_privileged_registration_blocked(
    client, request, fixture_name, password, test_event
):
    user = request.getfixturevalue(fixture_name)

    login(client, user, password)

    response = client.get(
        f'/registrations/register/{test_event.event_id}'
    )
    assert response.status_code == 403

    response = client.post(
        f'/registrations/register/{test_event.event_id}'
    )
    assert response.status_code == 403

    response = client.get('/registrations/')
    assert response.status_code == 403

    response = client.post('/registrations/cancel/99999')
    assert response.status_code == 403


def test_user_can_access_registration_form(
    client, regular_user, test_event
):
    login(client, regular_user, 'password123')

    response = client.get(
        f'/registrations/register/{test_event.event_id}'
    )

    assert response.status_code == 200


def test_user_can_access_registration_history(
    client, regular_user
):
    login(client, regular_user, 'password123')

    response = client.get('/registrations/')

    assert response.status_code == 200


def test_user_cannot_cancel_other_registration(
    client, regular_user, test_event, db
):
    registration = Registration(
        user_id=regular_user.user_id,
        event_id=test_event.event_id,
        status='registered'
    )

    db.session.add(registration)
    db.session.commit()

    registration_id = registration.registration_id

    from app.models import User

    another_user = User(
        full_name='Another User',
        username='another_user',
        email='another@test.com',
        role='user'
    )

    another_user.set_password('password123')

    db.session.add(another_user)
    db.session.commit()

    login(client, another_user, 'password123')

    response = client.post(
        f'/registrations/cancel/{registration_id}'
    )

    assert response.status_code == 403

    registration = db.session.get(
        Registration,
        registration_id
    )

    assert registration.status == 'registered'
