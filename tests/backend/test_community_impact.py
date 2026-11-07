"""Community moderation/privacy and environmental-impact maths (cited factors only)."""
import json
from datetime import datetime, timedelta
import pytest
from app import create_app, db
from app.models.user import User
from app.models.prediction import Prediction


@pytest.fixture
def client():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(client, email, admin=False, city='Pune'):
    client.post('/api/auth/register', json={'full_name': 'Neha Patil', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234', 'city': city})
    u = User.query.filter_by(email=email).first()
    u.created_at = datetime.utcnow() - timedelta(days=3)
    if admin:
        u.role = 'admin'
    db.session.commit()
    r = client.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'})
    return {'Authorization': f"Bearer {r.json['data']['token']}"}


def test_post_privacy_delete_rules_and_auto_hide(client):
    author = _login(client, 'author@t.com')
    others = [_login(client, f'u{i}@t.com') for i in range(3)]
    admin = _login(client, 'admin@t.com', admin=True)
    pid = client.post('/api/community/posts', headers=author, json={'type': 'tip', 'title': 'Rinse bottles', 'body': 'Rinse before recycling'}).json['data']['id']
    feed = client.get('/api/community/posts', headers=others[0])
    assert 'author@t.com' not in json.dumps(feed.json) and feed.json['data']['items'][0]['author'] == 'Neha P.'
    assert client.delete(f'/api/community/posts/{pid}', headers=others[0]).status_code == 403
    for h in others:
        client.post('/api/community/reports', headers=h, json={'item_type': 'post', 'item_id': pid, 'reason': 'spam'})
    assert client.get('/api/community/posts', headers=others[0]).json['data']['total'] == 0
    assert client.get('/api/admin/community/reports', headers=others[0]).status_code == 403
    assert len(client.get('/api/admin/community/reports', headers=admin).json['data']) == 3
    client.post(f'/api/admin/community/items/post/{pid}/restore', headers=admin)
    assert client.get('/api/community/posts', headers=others[0]).json['data']['total'] == 1


def test_challenge_progress_counts_real_confident_detections(client):
    admin, user = _login(client, 'admin@t.com', admin=True), _login(client, 'p@t.com')
    now = datetime.utcnow()
    cid = client.post('/api/admin/community/challenges', headers=admin, json={'title': 'Plastic week', 'target_count': 5, 'target_category': 'plastic',
                      'start_date': (now - timedelta(days=1)).isoformat(), 'end_date': (now + timedelta(days=6)).isoformat()}).json['data']['id']
    client.post(f'/api/community/challenges/{cid}/join', headers=user)
    uid = User.query.filter_by(email='p@t.com').first().id
    for cat, conf in [('plastic', 0.9), ('plastic', 0.3), ('glass', 0.9)]:
        db.session.add(Prediction(user_id=uid, image_filename='x', predicted_category=cat, confidence=conf, is_confident=conf >= 0.5))
    db.session.commit()
    ch = client.get('/api/community/challenges/', headers=user).json['data'][0]
    assert ch['progress'] == 1 and ch['participant_count'] == 1 and ch['joined']


def test_impact_uses_cited_factor_and_excludes_unverified(client):
    h = _login(client, 'e@t.com')
    client.post('/api/environmental/records', headers=h, json={'category': 'metal', 'weight_kg': 2})
    client.post('/api/environmental/records', headers=h, json={'category': 'textile', 'weight_kg': 1})
    assert client.post('/api/environmental/records', headers=h, json={'category': 'metal', 'weight_kg': -1}).status_code == 422
    d = client.get('/api/environmental/impact', headers=h).json['data']
    assert d['total_kg'] == 3.0
    assert d['co2e_kg'] == pytest.approx(2 * (0.02 + 4.39) * 1000 / 907.18474, abs=0.01)
    assert d['excluded_materials'] == ['textile'] and d['energy_kwh'] is None
    assert all(f['source'] for f in d['methodology']['factors'] if f['co2e_kg_per_kg'] is not None)
