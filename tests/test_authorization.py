
from app.models import Event


def login(client, user, password):
    client.post('/auth/login', data={
        'identifier': user.username,
        'password': password
    }, follow_redirects=True)


def test_organiser_access_allowed(client, organiser_user, test_event):
    login(client, organiser_user, 'organiserpass123')

    response = client.get('/events/create')
    assert response.status_code == 200

    response = client.get(f'/events/{test_event.event_id}/participants')
    assert response.status_code == 200


def test_regular_user_access_blocked(client, regular_user, test_event):
    login(client, regular_user, 'password123')

    response = client.get('/events/create')
    assert response.status_code == 403

    response = client.get(f'/events/{test_event.event_id}/participants')
    assert response.status_code == 403

    response = client.post(f'/events/delete/{test_event.event_id}')
    assert response.status_code == 403


def test_administrator_cannot_create_event(client, administrator_user):
    login(client, administrator_user, 'administratorpass123')

    response = client.get('/events/create')
    assert response.status_code == 403


def test_organiser_cannot_edit_other_event(
    client, organiser_user, second_event
):
    login(client, organiser_user, 'organiserpass123')

    response = client.get(f'/events/edit/{second_event.event_id}')
    assert response.status_code == 403

    response = client.post(f'/events/edit/{second_event.event_id}')
    assert response.status_code == 403


def test_organiser_cannot_delete_other_event(
    client, organiser_user, second_event, db
):
    login(client, organiser_user, 'organiserpass123')

    event_id = second_event.event_id

    response = client.post(f'/events/delete/{event_id}')
    assert response.status_code == 403

    event = db.session.get(Event, event_id)
    assert event is not None


def test_organiser_cannot_view_other_participants(
    client, organiser_user, second_event
):
    login(client, organiser_user, 'organiserpass123')

    response = client.get(
        f'/events/{second_event.event_id}/participants'
    )

    assert response.status_code == 403


def test_regular_user_cannot_access_my_events(client, regular_user):
    login(client, regular_user, 'password123')

    response = client.get('/events/my-events')
    assert response.status_code == 403


def test_administrator_cannot_view_participants(
    client, administrator_user, test_event
):
    login(client, administrator_user, 'administratorpass123')

    response = client.get(
        f'/events/{test_event.event_id}/participants'
    )

    assert response.status_code == 403
