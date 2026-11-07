"""SMS channel: Indian number normalisation, provider request shape, opt-in + custom notification email."""
import pytest
from app import create_app, db
from app.services import delivery_sms


class FakeResp:
    status_code, text = 201, '{"sid":"SM1"}'


@pytest.fixture
def client():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def test_normalise_indian_numbers():
    assert delivery_sms.normalise('7900126717') == '+917900126717'
    assert delivery_sms.normalise('+91 79001 26717') == '+917900126717'
    assert delivery_sms.normalise('07900126717') == '+917900126717'
    assert delivery_sms.normalise('12345') is None


def test_twilio_request(monkeypatch):
    for k, v in {'TWILIO_ACCOUNT_SID': 'AC123', 'TWILIO_AUTH_TOKEN': 'tok', 'TWILIO_FROM': '+15550001111'}.items():
        monkeypatch.setenv(k, v)
    sent = {}
    monkeypatch.setattr(delivery_sms.requests, 'post', lambda url, **kw: sent.update(url=url, **kw) or FakeResp())
    assert delivery_sms.send_sms('7900126717', 'New badge', 'Category Explorer') == 'ok'
    assert sent['url'].endswith('/Accounts/AC123/Messages.json') and sent['auth'] == ('AC123', 'tok')
    assert sent['data'] == {'From': '+15550001111', 'To': '+917900126717', 'Body': 'EcoVision AI: New badge - Category Explorer'}


def test_sms_is_opt_in_and_uses_profile_phone(client, monkeypatch):
    monkeypatch.setenv('FAST2SMS_API_KEY', 'k')
    calls = []
    monkeypatch.setattr(delivery_sms.requests, 'post', lambda url, **kw: calls.append(kw['json']) or FakeResp())
    client.post('/api/auth/register', json={'full_name': 'Raj H', 'email': 'r@t.com', 'phone': '7900126717', 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    h = {'Authorization': 'Bearer ' + client.post('/api/auth/login', json={'email': 'r@t.com', 'password': 'Test@1234'}).json['data']['token']}
    assert {'channel': 'sms', 'result': 'off'} in client.post('/api/notifications/channels/test', headers=h).json['data']  # nothing enabled yet
    client.put('/api/rewards/preferences', headers=h, json={'sms_enabled': True})
    assert {'channel': 'sms', 'result': 'ok'} in client.post('/api/notifications/channels/test', headers=h).json['data']
    assert calls[0]['numbers'] == '7900126717' and calls[0]['message'].startswith('EcoVision AI: Test notification')
    st = client.get('/api/notifications/channels', headers=h).json['data']['sms']
    assert st == {'available': True, 'enabled': True, 'phone': '7900126717'}


def test_custom_notification_email_validation(client):
    client.post('/api/auth/register', json={'full_name': 'Raj H', 'email': 'r2@t.com', 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    h = {'Authorization': 'Bearer ' + client.post('/api/auth/login', json={'email': 'r2@t.com', 'password': 'Test@1234'}).json['data']['token']}
    assert client.put('/api/rewards/preferences', headers=h, json={'notify_email': 'not-an-email'}).status_code == 422
    client.put('/api/rewards/preferences', headers=h, json={'notify_email': 'Someone@Example.com'})
    assert client.get('/api/notifications/channels', headers=h).json['data']['email']['address'] == 'someone@example.com'
