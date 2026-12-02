from bs4 import BeautifulSoup
from tests.helpers import details
from app.services.registration_service import register_user_for_event

def test_frontend_dashboard(client, administrator_user):
    client.post('/auth/login', data={'identifier': administrator_user.username, 'password':'administratorpass123'})
    response = client.get('/dashboard/')
    assert response.status_code == 200
    soup = BeautifulSoup(response.data, 'html.parser')
    assert len(soup.select('.stat-card')) == 6
    assert soup.select_one('.dashboard-stats')

def test_frontend_events_empty_state(client):
    response = client.get('/events/')
    soup = BeautifulSoup(response.data, 'html.parser')
    assert response.status_code == 200
    assert 'No Events Found' in soup.select_one('.events-empty-state').text

def test_frontend_table_responsiveness(client, organiser_user, test_event, regular_user):
    register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    client.post('/auth/login', data={'identifier': organiser_user.username, 'password':'organiserpass123'})
    response = client.get(f'/events/{test_event.event_id}/participants')
    assert response.status_code == 200
    soup = BeautifulSoup(response.data, 'html.parser')
    assert soup.select_one('.table-responsive table.participants-table')
