import pytest
from app.models import Registration, User
from tests.helpers import details

def test_registration_pass_and_cancel(client, regular_user, test_event, db):
    client.post('/auth/login', data={'identifier':regular_user.username,'password':'password123'})
    url = f'/registrations/register/{test_event.event_id}'
    response = client.post(url, data=details(regular_user), follow_redirects=True)
    assert b'Registration Confirmed' in response.data
    reg = Registration.query.filter_by(user_id=regular_user.user_id, event_id=test_event.event_id).one()
    assert reg.status == 'registered'
    assert b'already registered' in client.post(url,data=details(regular_user),follow_redirects=True).data
    pass_url = f'/registrations/pass/{reg.registration_id}'
    assert client.get(pass_url).status_code == 200
    client.post(f'/registrations/cancel/{reg.registration_id}')
    assert reg.status == 'cancelled'
    assert client.get(pass_url).status_code == 404

@pytest.mark.parametrize('field,value',[('participant_mobile','123'),('participant_email','invalid'),('participant_department','invalid'),('participant_year_class','invalid')])
def test_invalid_participant(client, regular_user, test_event, field, value):
    client.post('/auth/login',data={'identifier':regular_user.username,'password':'password123'})
    data = details(regular_user); data[field] = value
    response = client.post(f'/registrations/register/{test_event.event_id}',data=data)
    assert response.status_code == 200
    assert Registration.query.count() == 0

def test_other_user_pass_denied(client, regular_user, test_event, db):
    reg = Registration(user_id=regular_user.user_id,event_id=test_event.event_id,status='registered')
    other = User(full_name='Other',email='other@test.com',username='other',role='user')
    other.set_password('password123'); db.session.add_all([reg,other]); db.session.commit()
    client.post('/auth/login',data={'identifier':'other','password':'password123'})
    assert client.get(f'/registrations/pass/{reg.registration_id}').status_code == 403
