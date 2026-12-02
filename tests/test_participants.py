from tests.helpers import details
from app.services.registration_service import register_user_for_event

def test_participants_view_organiser(client, organiser_user, regular_user, test_event):
    register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    client.post('/auth/login', data={'identifier': organiser_user.username, 'password':'organiserpass123'})
    response = client.get(f'/events/{test_event.event_id}/participants')
    assert response.status_code == 200
    assert b'Participants' in response.data
    assert regular_user.full_name.encode() in response.data

def test_participants_empty_state(client, organiser_user, test_event):
    client.post('/auth/login', data={'identifier': organiser_user.username, 'password':'organiserpass123'})
    response = client.get(f'/events/{test_event.event_id}/participants')
    assert response.status_code == 200
    assert b'No Participants Yet' in response.data

def test_participants_invalid_event(client, organiser_user):
    client.post('/auth/login', data={'identifier': organiser_user.username, 'password':'organiserpass123'})
    assert client.get('/events/9999/participants').status_code == 404
