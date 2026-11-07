"""Suggest-a-place: validation, rate limit, hidden until verified, admin verify/reject with notifications."""
import pytest
from app import create_app, db
from app.models.user import User


@pytest.fixture
def client():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(client, email, admin=False):
    client.post('/api/auth/register', json={'full_name': 'Sam Rao', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    if admin:
        User.query.filter_by(email=email).first().role = 'admin'
        db.session.commit()
    r = client.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'})
    return {'Authorization': f"Bearer {r.json['data']['token']}"}


PLACE = {'name': 'Ramesh Kabadiwala', 'latitude': 18.52, 'longitude': 73.85, 'materials': ['Paper', 'Metal'], 'address': 'Near market'}


def test_validation(client):
    h = _login(client, 'u@t.com')
    assert client.post('/api/places/suggestions', headers=h, json={**PLACE, 'latitude': None}).status_code == 422
    assert client.post('/api/places/suggestions', headers=h, json={**PLACE, 'materials': []}).status_code == 422
    assert client.post('/api/places/suggestions', headers=h, json={**PLACE, 'latitude': 123}).status_code == 422


def test_hidden_until_verified_then_public_and_notified(client, monkeypatch):
    from app.services import osm_service
    monkeypatch.setattr(osm_service, 'search_nearby', lambda *a: [])
    user, admin = _login(client, 'u@t.com'), _login(client, 'a@t.com', admin=True)
    cid = client.post('/api/places/suggestions', headers=user, json=PLACE).json['data']['id']
    near = '/api/places/nearby?lat=18.52&lon=73.85&radius_km=2&type=scrap'
    assert client.get(near).json['data']['places'] == []
    assert client.get(f'/api/centres/{cid}').status_code == 404
    assert client.get('/api/places/suggestions/mine', headers=user).json['data'][0]['status'] == 'pending review'
    assert client.post(f'/api/admin/centres-review/{cid}/verify', headers=user).status_code == 403
    assert client.get('/api/admin/centres-review?status=pending', headers=admin).json['data']['pending_count'] == 1
    assert client.post(f'/api/admin/centres-review/{cid}/verify', headers=admin).status_code == 200
    places = client.get(near).json['data']['places']
    assert places[0]['name'] == 'Ramesh Kabadiwala' and places[0]['source'] == 'Community suggestion (verified)'
    notes = client.get('/api/notifications/', headers=user).json['data']['items']
    assert any('is now on the map' in n['title'] for n in notes)


def test_reject_and_rate_limit(client):
    user, admin = _login(client, 'u@t.com'), _login(client, 'a@t.com', admin=True)
    ids = [client.post('/api/places/suggestions', headers=user, json={**PLACE, 'name': f'Place {i}'}).json['data']['id'] for i in range(5)]
    assert client.post('/api/places/suggestions', headers=user, json=PLACE).status_code == 429
    assert client.post(f'/api/admin/centres-review/{ids[0]}/reject', headers=admin, json={'reason': 'Closed'}).status_code == 200
    assert len(client.get('/api/places/suggestions/mine', headers=user).json['data']) == 4
