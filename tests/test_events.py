from datetime import datetime, timedelta
from app.models import Event
from app.extensions import db


def login_organiser(client, organiser_user):
    client.post('/auth/login', data={
        'identifier': organiser_user.username,
        'password': 'organiserpass123'
    }, follow_redirects=True)


def test_create_event_success(client, organiser_user):
    login_organiser(client, organiser_user)

    date_str = (
        datetime.now() + timedelta(days=10)
    ).strftime('%Y-%m-%d')

    response = client.post('/events/create', data={
        'title': 'New Test Event',
        'event_type': 'Workshop',
        'capacity': '50',
        'description': 'A new event',
        'event_date': date_str,
        'event_time': '14:00',
        'end_date': date_str, 'end_time': '16:00',
        'registration_deadline': date_str + 'T13:00', 'fee': '0',
        'venue': 'Room 101',
        'organizer': 'Organiser Team'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Event Created Successfully' in response.data

    event = Event.query.filter_by(
        event_name='New Test Event'
    ).first()

    assert event is not None
    assert event.organiser_id == organiser_user.user_id


def test_create_event_invalid_capacity(client, organiser_user):
    login_organiser(client, organiser_user)

    date_str = (
        datetime.now() + timedelta(days=10)
    ).strftime('%Y-%m-%d')

    response = client.post('/events/create', data={
        'title': 'Bad Capacity Event',
        'event_type': 'Workshop',
        'capacity': '0',
        'description': 'A new event',
        'event_date': date_str,
        'event_time': '14:00',
        'end_date': date_str, 'end_time': '16:00',
        'registration_deadline': date_str + 'T13:00', 'fee': '0',
        'venue': 'Room 101',
        'organizer': 'Organiser Team'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Capacity must be greater than 0.' in response.data

    event = Event.query.filter_by(
        event_name='Bad Capacity Event'
    ).first()

    assert event is None


def test_edit_event(client, organiser_user, test_event):
    login_organiser(client, organiser_user)

    response = client.post(
        f'/events/edit/{test_event.event_id}',
        data={
            'title': 'Updated Event Title',
            'event_type': test_event.event_type,
            'capacity': test_event.capacity,
            'description': test_event.description,
            'event_date': test_event.event_date.strftime('%Y-%m-%d'),
            'event_time': test_event.event_time.strftime('%H:%M'),
            'end_date': test_event.event_date.isoformat(), 'end_time': '12:00',
            'registration_deadline': test_event.event_date.isoformat() + 'T09:00', 'fee': '0',
            'venue': 'New Venue',
            'organizer': test_event.organizer
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b'Event Updated Successfully' in response.data

    event = db.session.get(Event, test_event.event_id)

    assert event.event_name == 'Updated Event Title'
    assert event.venue == 'New Venue'
    assert event.organiser_id == organiser_user.user_id


def test_delete_event(client, organiser_user, test_event):
    login_organiser(client, organiser_user)

    event_id = test_event.event_id

    response = client.post(
        f'/events/delete/{event_id}',
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b'Event Deleted Successfully' in response.data

    event = db.session.get(Event, event_id)
    assert event is None


def test_missing_event(client):
    response = client.get(
        '/events/99999',
        follow_redirects=True
    )

    assert response.status_code == 404
    assert b'Page Not Found' in response.data


def test_my_events_shows_only_owned_events(
    client, organiser_user, test_event, second_event
):
    login_organiser(client, organiser_user)

    response = client.get('/events/my-events')

    assert response.status_code == 200
    assert b'Test Event' in response.data
    assert b'Second Organiser Event' not in response.data
