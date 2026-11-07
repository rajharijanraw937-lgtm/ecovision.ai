"""Login brute-force and mass-registration limits (enabled here; disabled for the rest of the test suite)."""
import pytest
from app import create_app, db, limiter
from app.config import TestingConfig


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(TestingConfig, 'RATELIMIT_ENABLED', True)
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        limiter.reset()
        yield app.test_client()
        limiter.reset()
        db.drop_all()


def test_login_is_limited_per_ip_and_email(client):
    client.post('/api/auth/register', json={'full_name': 'Rate User', 'email': 'r@t.com', 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    codes = [client.post('/api/auth/login', json={'email': 'r@t.com', 'password': 'wrong'}).status_code for _ in range(16)]
    assert codes[:15] == [401] * 15 and codes[15] == 429
    # a different account from the same IP is not locked out by someone guessing r@t.com
    assert client.post('/api/auth/login', json={'email': 'other@t.com', 'password': 'x'}).status_code == 401
    # the real client IP comes from the proxy header, so another client is unaffected
    assert client.post('/api/auth/login', json={'email': 'r@t.com', 'password': 'Test@1234'},
                       headers={'X-Forwarded-For': '203.0.113.9'}).status_code == 200


def test_registration_is_limited_per_ip(client):
    def reg(i):
        return client.post('/api/auth/register', json={'full_name': 'Bulk User', 'email': f'b{i}@t.com', 'password': 'Test@1234', 'confirm_password': 'Test@1234'}).status_code
    codes = [reg(i) for i in range(31)]
    assert codes[:30] == [201] * 30 and codes[30] == 429


def test_production_refuses_default_secrets(monkeypatch):
    monkeypatch.delenv('SECRET_KEY', raising=False)
    with pytest.raises(RuntimeError, match='SECRET_KEY'):
        create_app('production')
