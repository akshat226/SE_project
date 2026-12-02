
import pytest
from app.models import Registration, AdminRequest


def login(client, user, password):
    client.post('/auth/login', data={
        'identifier': user.username,
        'password': password
    })


def test_administrator_dashboard(
    client, administrator_user
):
    login(client, administrator_user, 'administratorpass123')

    response = client.get('/dashboard/')

    assert response.status_code == 200
    assert b'ADMINISTRATOR DASHBOARD' in response.data
    assert b'Pending Requests' in response.data
    assert b'Normal Users' in response.data
    assert b'Organiser Requests' in response.data


def test_organiser_dashboard(client, organiser_user):
    login(client, organiser_user, 'organiserpass123')

    response = client.get('/dashboard/')

    assert response.status_code == 200
    assert b'ORGANISER DASHBOARD' in response.data
    assert b'My Events' in response.data
    assert b'Create New Event' in response.data
    assert b'Pending Requests' not in response.data


def test_user_dashboard(client, regular_user):
    login(client, regular_user, 'password123')

    response = client.get('/dashboard/')

    assert response.status_code == 200
    assert b'USER DASHBOARD' in response.data
    assert b'My Registrations' in response.data
    assert b'Upcoming Registered Events' in response.data
    assert b'Pending Requests' not in response.data


@pytest.mark.parametrize('fixture_name,password,allowed,blocked', [
    (
        'administrator_user',
        'administratorpass123',
        ['/developer/admin-requests'],
        ['/events/create', '/events/my-events', '/registrations/']
    ),
    (
        'organiser_user',
        'organiserpass123',
        ['/events/create', '/events/my-events'],
        ['/developer/admin-requests', '/registrations/']
    ),
    (
        'regular_user',
        'password123',
        ['/registrations/'],
        ['/events/create', '/events/my-events',
         '/developer/admin-requests']
    )
])
def test_role_specific_navigation(
    client, request, fixture_name,
    password, allowed, blocked
):
    user = request.getfixturevalue(fixture_name)

    login(client, user, password)

    response = client.get('/dashboard/')

    assert response.status_code == 200

    for path in allowed:
        assert f'href="{path}"'.encode() in response.data

    for path in blocked:
        assert f'href="{path}"'.encode() not in response.data


def test_organiser_statistics_are_personal(
    client, organiser_user, regular_user,
    test_event, second_event, db
):
    db.session.add(Registration(
        user_id=regular_user.user_id,
        event_id=second_event.event_id,
        status='registered'
    ))

    db.session.commit()

    login(client, organiser_user, 'organiserpass123')

    response = client.get('/dashboard/')

    assert response.status_code == 200

    numbers = response.data.split(b'class="stat-number">')[1:]
    numbers = [
        int(number.split(b'</div>')[0].strip())
        for number in numbers
    ]

    # Own events, upcoming events, own registrations
    assert numbers == [1, 1, 0]


def test_user_statistics_exclude_cancelled_registrations(
    client, regular_user, test_event, second_event, db
):
    db.session.add_all([
        Registration(
            user_id=regular_user.user_id,
            event_id=test_event.event_id,
            status='registered'
        ),
        Registration(
            user_id=regular_user.user_id,
            event_id=second_event.event_id,
            status='cancelled'
        )
    ])

    db.session.commit()

    login(client, regular_user, 'password123')

    response = client.get('/dashboard/')

    assert response.status_code == 200

    numbers = response.data.split(b'class="stat-number">')[1:]
    numbers = [
        int(number.split(b'</div>')[0].strip())
        for number in numbers
    ]

    # Upcoming events, active registrations,
    # upcoming registered events
    assert numbers == [2, 1, 1]


def test_administrator_pending_request_count(
    client, administrator_user, regular_user, db
):
    db.session.add(AdminRequest(
        user_id=regular_user.user_id,
        status='pending'
    ))

    db.session.commit()

    login(client, administrator_user, 'administratorpass123')

    response = client.get('/dashboard/')

    assert response.status_code == 200

    numbers = response.data.split(b'class="stat-number">')[1:]
    numbers = [
        int(number.split(b'</div>')[0].strip())
        for number in numbers
    ]

    assert numbers[4] == 1


def test_guest_dashboard_access_blocked(client):
    response = client.get('/dashboard/')

    assert response.status_code in [302, 401]


def test_registration_account_options(client):
    response = client.get('/auth/register')

    assert response.status_code == 200
    assert b'value="user"' in response.data
    assert b'value="organiser"' in response.data
    assert b'value="admin"' not in response.data
    assert b'value="administrator"' not in response.data
    assert b'value="developer"' not in response.data
