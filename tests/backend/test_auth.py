"""
Backend authentication tests.
Run with: cd backend && pytest tests/ -v
Requires: TEST_DATABASE_URL env variable (or uses SQLite in-memory)
"""
import pytest
import json

@pytest.fixture
def app():
    from app import create_app, db
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    client.post('/api/auth/register', json={
        'full_name': 'Test User', 'email': 'test@example.com',
        'password': 'Test@1234', 'confirm_password': 'Test@1234', 'city': 'Sydney'
    })
    res = client.post('/api/auth/login', json={'email': 'test@example.com', 'password': 'Test@1234'})
    token = json.loads(res.data)['data']['token']
    return {'Authorization': f'Bearer {token}'}

def test_register_success(client):
    res = client.post('/api/auth/register', json={
        'full_name': 'Jane Smith', 'email': 'jane@example.com',
        'password': 'Test@1234', 'confirm_password': 'Test@1234', 'city': 'Melbourne'
    })
    assert res.status_code == 201
    data = json.loads(res.data)
    assert data['success'] is True
    assert 'token' in data['data']

def test_register_duplicate_email(client):
    payload = {'full_name': 'Dup User', 'email': 'dup@example.com', 'password': 'Test@1234', 'confirm_password': 'Test@1234'}
    client.post('/api/auth/register', json=payload)
    res = client.post('/api/auth/register', json=payload)
    assert res.status_code == 409

def test_register_invalid_password(client):
    res = client.post('/api/auth/register', json={
        'full_name': 'Bob', 'email': 'bob@example.com',
        'password': 'short', 'confirm_password': 'short'
    })
    assert res.status_code == 422

def test_login_success(client):
    client.post('/api/auth/register', json={
        'full_name': 'Alice', 'email': 'alice@test.com',
        'password': 'Test@1234', 'confirm_password': 'Test@1234'
    })
    res = client.post('/api/auth/login', json={'email': 'alice@test.com', 'password': 'Test@1234'})
    assert res.status_code == 200
    assert 'token' in json.loads(res.data)['data']

def test_login_invalid_credentials(client):
    res = client.post('/api/auth/login', json={'email': 'nobody@example.com', 'password': 'wrong'})
    assert res.status_code == 401

def test_get_profile_authenticated(client, auth_headers):
    res = client.get('/api/auth/profile', headers=auth_headers)
    assert res.status_code == 200
    assert 'email' in json.loads(res.data)['data']

def test_get_profile_unauthenticated(client):
    res = client.get('/api/auth/profile')
    assert res.status_code == 401

def test_change_password(client, auth_headers):
    res = client.post('/api/auth/change-password', headers=auth_headers, json={
        'current_password': 'Test@1234',
        'new_password': 'NewPass@5678',
        'confirm_password': 'NewPass@5678'
    })
    assert res.status_code == 200

def test_change_password_wrong_current(client, auth_headers):
    res = client.post('/api/auth/change-password', headers=auth_headers, json={
        'current_password': 'wrongpassword',
        'new_password': 'NewPass@5678',
        'confirm_password': 'NewPass@5678'
    })
    assert res.status_code == 400
