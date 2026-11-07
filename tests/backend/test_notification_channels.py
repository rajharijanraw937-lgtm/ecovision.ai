"""Email + Web Push delivery, end to end against real local servers (no mocks of the send path)."""
import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import http_ece
import pytest
from aiosmtpd.controller import Controller
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from app import create_app, db
from app.services import delivery_push


class Sink:
    def __init__(self):
        self.messages = []

    async def handle_DATA(self, server, session, envelope):
        self.messages.append((envelope.rcpt_tos, envelope.content.decode()))
        return '250 OK'


@pytest.fixture
def smtp(monkeypatch):
    sink = Sink()
    ctl = Controller(sink, hostname='127.0.0.1', port=8025)
    ctl.start()
    monkeypatch.setenv('SMTP_HOST', '127.0.0.1'); monkeypatch.setenv('SMTP_PORT', '8025'); monkeypatch.setenv('SMTP_TLS', 'none')
    yield sink
    ctl.stop()


@pytest.fixture
def client():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(client, email='n@t.com'):
    client.post('/api/auth/register', json={'full_name': 'Nia Das', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    return {'Authorization': f"Bearer {client.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'}).json['data']['token']}"}


def test_email_is_opt_in_and_delivered(client, smtp):
    h = _login(client)
    from app.services.notification_service import notify
    from app.models.user import User
    uid = User.query.filter_by(email='n@t.com').first().id
    notify(uid, 'info', 'Before opt-in', 'x')
    assert smtp.messages == []
    assert client.get('/api/notifications/channels', headers=h).json['data']['email']['available'] is True
    client.put('/api/rewards/preferences', headers=h, json={'email_enabled': True})
    notify(uid, 'info', 'Collection drive on Saturday', 'Bring dry waste')
    assert len(smtp.messages) == 1 and smtp.messages[0][0] == ['n@t.com']
    assert 'Subject: EcoVision AI: Collection drive on Saturday' in smtp.messages[0][1]
    assert {'channel': 'email', 'result': 'ok'} in client.post('/api/notifications/channels/test', headers=h).json['data']


def test_web_push_payload_is_encrypted_and_decryptable():
    received = {}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            received['body'] = self.rfile.read(int(self.headers['Content-Length']))
            received['headers'] = dict(self.headers)
            self.send_response(201); self.end_headers()

        def log_message(self, *a):
            pass

    server = HTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=server.handle_request, daemon=True).start()
    browser_key = ec.generate_private_key(ec.SECP256R1())  # plays the role of the browser's subscription key
    pub = browser_key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    auth = b'0123456789abcdef'
    b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()  # noqa: E731
    sub = {'endpoint': f'http://127.0.0.1:{server.server_port}/push/abc', 'keys': {'p256dh': b64(pub), 'auth': b64(auth)}}
    assert delivery_push.send_push(sub, 'New badge', 'Category Explorer', '/dashboard/rewards') == 'ok'
    plain = http_ece.decrypt(received['body'], private_key=browser_key, auth_secret=auth, version='aes128gcm')
    assert json.loads(plain) == {'title': 'New badge', 'body': 'Category Explorer', 'url': '/dashboard/rewards'}
    auth_header = {k.lower(): v for k, v in received['headers'].items()}['authorization']
    assert auth_header.startswith('vapid t=') and auth_header.endswith(f"k={delivery_push.keys()['public']}")


def test_push_subscription_validation_and_ownership(client):
    h = _login(client)
    bad = client.post('/api/notifications/channels/push/subscribe', headers=h, json={'endpoint': 'http://evil', 'keys': {}})
    assert bad.status_code == 422
    good = {'endpoint': 'https://fcm.googleapis.com/fcm/send/xyz', 'keys': {'p256dh': 'BAAA', 'auth': 'AAAA'}}
    assert client.post('/api/notifications/channels/push/subscribe', headers=h, json=good).status_code == 201
    st = client.get('/api/notifications/channels', headers=h).json['data']['push']
    assert st['enabled'] is True and st['devices'] == 1 and len(st['public_key']) > 80
    client.post('/api/notifications/channels/push/unsubscribe', headers=h, json={'endpoint': good['endpoint']})
    assert client.get('/api/notifications/channels', headers=h).json['data']['push']['enabled'] is False


def test_daily_reminder_cli_sends_once_and_emails(client, smtp):
    h = _login(client, 'idle@t.com')
    client.put('/api/rewards/preferences', headers=h, json={'email_enabled': True})
    runner = client.application.test_cli_runner()
    assert 'Daily reminders sent: 1' in runner.invoke(args=['send-daily-reminders']).output
    assert 'Daily reminders sent: 0' in runner.invoke(args=['send-daily-reminders']).output
    assert len(smtp.messages) == 1 and "Subject: EcoVision AI: Don't break your streak!" in smtp.messages[0][1]


def test_push_through_stored_subscription_end_to_end(client):
    """Regression: the DB subscription must be handed to pywebpush in toJSON() shape (keys nested)."""
    received = {}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            received['body'] = self.rfile.read(int(self.headers['Content-Length']))
            self.send_response(201); self.end_headers()

        def log_message(self, *a):
            pass

    server = HTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=server.handle_request, daemon=True).start()
    key = ec.generate_private_key(ec.SECP256R1())
    pub = key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()  # noqa: E731
    h = _login(client, 'push@t.com')
    from app.models.push_subscription import PushSubscription
    from app.models.preference import UserPreference
    from app.models.user import User
    uid = User.query.filter_by(email='push@t.com').first().id
    db.session.add(PushSubscription(user_id=uid, endpoint=f'http://127.0.0.1:{server.server_port}/p', p256dh=b64(pub), auth=b64(b'0123456789abcdef')))
    UserPreference.get_or_create(uid).push_enabled = True
    db.session.commit()
    data = client.post('/api/notifications/channels/test', headers=h).json['data']
    assert {'channel': 'push', 'result': 'ok'} in data and {'channel': 'in_app', 'result': 'ok'} in data
    plain = http_ece.decrypt(received['body'], private_key=key, auth_secret=b'0123456789abcdef', version='aes128gcm')
    assert json.loads(plain)['title'] == 'Test notification'


def test_send_test_without_channels_still_reports_honestly(client):
    h = _login(client, 'none@t.com')
    client.put('/api/rewards/preferences', headers=h, json={'email_enabled': True})
    data = {r['channel']: r['result'] for r in client.post('/api/notifications/channels/test', headers=h).json['data']}
    assert data['in_app'] == 'ok' and data['email'].startswith('not sent') and data['sms'] == 'off'
    assert any(n['title'] == 'Test notification' for n in client.get('/api/notifications/', headers=h).json['data']['items'])
