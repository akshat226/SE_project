
import pytest
from app.models import User, AdminRequest
from app.constants import ROLE_USER, ROLE_ORGANISER


def login(client, user, password):
    client.post('/auth/login', data={
        'identifier': user.username,
        'password': password
    })


@pytest.fixture
def pending_request(db, regular_user):
    access_request = AdminRequest(
        user_id=regular_user.user_id,
        status='pending'
    )

    db.session.add(access_request)
    db.session.commit()

    return access_request


def test_organiser_signup_creates_pending_request(client, db):
    response = client.post('/auth/register', data={
        'full_name': 'New Organiser',
        'username': 'new_organiser',
        'email': 'neworganiser@test.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'account_type': 'organiser'
    }, follow_redirects=True)

    assert response.status_code == 200

    user = User.query.filter_by(
        username='new_organiser'
    ).first()

    assert user is not None
    assert user.role == ROLE_USER

    access_request = AdminRequest.query.filter_by(
        user_id=user.user_id
    ).first()

    assert access_request is not None
    assert access_request.status == 'pending'


def test_administrator_signup_blocked(client, db):
    client.post('/auth/register', data={
        'full_name': 'Unauthorized Administrator',
        'username': 'fake_admin',
        'email': 'fakeadmin@test.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'account_type': 'administrator'
    })

    user = User.query.filter_by(
        username='fake_admin'
    ).first()

    assert user is None


def test_administrator_can_view_requests(
    client, administrator_user, pending_request
):
    login(client, administrator_user, 'administratorpass123')

    response = client.get('/developer/admin-requests')

    assert response.status_code == 200
    assert b'regular_user' in response.data


def test_administrator_can_approve_request(
    client, administrator_user, regular_user,
    pending_request, db
):
    login(client, administrator_user, 'administratorpass123')

    request_id = pending_request.request_id
    user_id = regular_user.user_id

    response = client.post(
        f'/developer/admin-requests/{request_id}/approve',
        follow_redirects=True
    )

    assert response.status_code == 200

    user = db.session.get(User, user_id)
    access_request = db.session.get(AdminRequest, request_id)

    assert user.role == ROLE_ORGANISER
    assert access_request.status == 'approved'
    assert access_request.reviewed_at is not None
    assert access_request.reviewed_by == administrator_user.user_id


def test_administrator_can_reject_request(
    client, administrator_user, regular_user,
    pending_request, db
):
    login(client, administrator_user, 'administratorpass123')

    request_id = pending_request.request_id

    response = client.post(
        f'/developer/admin-requests/{request_id}/reject',
        follow_redirects=True
    )

    assert response.status_code == 200

    access_request = db.session.get(AdminRequest, request_id)

    assert access_request.status == 'rejected'
    assert access_request.reviewed_at is not None
    assert access_request.reviewed_by == administrator_user.user_id
    assert regular_user.role == ROLE_USER


@pytest.mark.parametrize('fixture_name,password', [
    ('regular_user', 'password123'),
    ('organiser_user', 'organiserpass123')
])
def test_unauthorized_request_review_blocked(
    client, request, fixture_name, password,
    pending_request, db
):
    user = request.getfixturevalue(fixture_name)

    login(client, user, password)

    request_id = pending_request.request_id

    response = client.get('/developer/admin-requests')
    assert response.status_code == 403

    response = client.post(
        f'/developer/admin-requests/{request_id}/approve'
    )
    assert response.status_code == 403

    response = client.post(
        f'/developer/admin-requests/{request_id}/reject'
    )
    assert response.status_code == 403

    access_request = db.session.get(AdminRequest, request_id)
    assert access_request.status == 'pending'


def test_reviewed_request_cannot_be_processed_again(
    client, administrator_user, regular_user,
    pending_request, db
):
    login(client, administrator_user, 'administratorpass123')

    request_id = pending_request.request_id

    client.post(
        f'/developer/admin-requests/{request_id}/approve'
    )

    access_request = db.session.get(AdminRequest, request_id)
    assert access_request.status == 'approved'

    original_review_time = access_request.reviewed_at

    client.post(
        f'/developer/admin-requests/{request_id}/approve'
    )

    client.post(
        f'/developer/admin-requests/{request_id}/reject'
    )

    access_request = db.session.get(AdminRequest, request_id)

    assert access_request.status == 'approved'
    assert access_request.reviewed_at == original_review_time
    assert regular_user.role == ROLE_ORGANISER


def test_inactive_user_cannot_be_promoted(
    client, administrator_user, regular_user,
    pending_request, db
):
    regular_user.is_active = False
    db.session.commit()

    login(client, administrator_user, 'administratorpass123')

    client.post(
        f'/developer/admin-requests/{pending_request.request_id}/approve'
    )

    assert regular_user.role == ROLE_USER
    assert pending_request.status == 'pending'


def test_administrator_cannot_approve_own_request(
    client, administrator_user, db
):
    access_request = AdminRequest(
        user_id=administrator_user.user_id,
        status='pending'
    )

    db.session.add(access_request)
    db.session.commit()

    login(client, administrator_user, 'administratorpass123')

    client.post(
        f'/developer/admin-requests/{access_request.request_id}/approve'
    )

    assert access_request.status == 'pending'
    assert administrator_user.role == 'administrator'
