def login(client, user, password):
    client.post('/auth/login', data={'identifier': user.username, 'password': password})


def test_oversight_privacy(client, administrator_user, regular_user, test_event):
    login(client, administrator_user, 'administratorpass123')
    response = client.get('/developer/oversight')
    assert response.status_code == 200
    assert regular_user.username.encode() in response.data
    assert regular_user.email.encode() not in response.data
    assert test_event.event_name.encode() in response.data


def test_suspend_restore(client, administrator_user, regular_user):
    login(client, administrator_user, 'administratorpass123')
    url = f'/developer/accounts/{regular_user.user_id}/toggle'
    assert client.post(url).status_code == 302
    assert not regular_user.is_active
    assert client.post(url).status_code == 302
    assert regular_user.is_active


def test_user_cannot_manage_accounts(client, regular_user, organiser_user):
    login(client, regular_user, 'password123')
    assert client.get('/developer/oversight').status_code == 403
    assert client.post(f'/developer/accounts/{organiser_user.user_id}/toggle').status_code == 403
    assert organiser_user.is_active


def test_administrator_cannot_suspend_self(client, administrator_user):
    login(client, administrator_user, 'administratorpass123')
    assert client.post(f'/developer/accounts/{administrator_user.user_id}/toggle').status_code == 403
