from unittest.mock import patch
from app.services.registration_service import register_user_for_event
from app.services.event_service import update_event
from tests.helpers import details, event_data

@patch('app.services.email_service._send_email')
def test_registration_email_sent(mock_send_email, regular_user, test_event):
    register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    mock_send_email.assert_called_once()
    assert mock_send_email.call_args.kwargs['recipient'] == regular_user.email
    assert 'Registration Confirmed' in mock_send_email.call_args.kwargs['subject']

@patch('app.services.email_service._send_email')
def test_event_update_email_sent(mock_send_email, regular_user, test_event):
    register_user_for_event(test_event.event_id, regular_user, details(regular_user))
    mock_send_email.reset_mock()
    update_event(test_event.event_id, event_data(test_event, venue='New Global Venue'))
    mock_send_email.assert_called_once()
    assert mock_send_email.call_args.kwargs['recipient'] == regular_user.email
    assert 'Venue Change' in mock_send_email.call_args.kwargs['subject']
