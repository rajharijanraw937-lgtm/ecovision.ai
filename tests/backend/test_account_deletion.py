"""Deleting a user removes every dependent row (works with enforced foreign keys) and their files."""
import io
import numpy as np
import cv2
import pytest
from sqlalchemy import event
from app import create_app, db
import app.routes.predict as predict_routes


@pytest.fixture
def client(tmp_path, monkeypatch):
    app = create_app('testing')
    app.config['UPLOAD_FOLDER'] = str(tmp_path)
    monkeypatch.setattr(predict_routes, 'classify_image', lambda p: {'category': 'paper', 'confidence': 0.9, 'is_confident': True, 'top_predictions': [], 'recycling_tip': ''})
    with app.app_context():
        event.listen(db.engine, 'connect', lambda conn, rec: conn.execute('PRAGMA foreign_keys=ON'))
        db.engine.dispose()
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(c, email, admin=False):
    c.post('/api/auth/register', json={'full_name': 'Del User', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234', 'city': 'Pune'})
    if admin:
        from app.models.user import User
        User.query.filter_by(email=email).first().role = 'admin'; db.session.commit()
    return {'Authorization': f"Bearer {c.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'}).json['data']['token']}"}


def test_user_with_lots_of_data_is_fully_deleted(client, tmp_path):
    h, other = _login(client, 'gone@t.com'), _login(client, 'stay@t.com')
    img = io.BytesIO(cv2.imencode('.jpg', np.full((40, 40, 3), 120, np.uint8))[1].tobytes())
    client.post('/api/predict/image', headers=h, data={'image': (img, 'a.jpg')}, content_type='multipart/form-data')
    pid = client.post('/api/community/posts', headers=h, json={'type': 'tip', 'title': 'Tip', 'body': 'Body'}).json['data']['id']
    client.post(f'/api/community/posts/{pid}/like', headers=other)
    client.post(f'/api/community/posts/{pid}/comments', headers=other, json={'body': 'Nice'})
    client.post('/api/environmental/records', headers=h, json={'category': 'paper', 'weight_kg': 1})
    client.put('/api/rewards/preferences', headers=h, json={'leaderboard_opt_in': True})
    assert len(list(tmp_path.glob('*.jpg'))) == 1
    assert client.post('/api/places/suggestions', headers=h, json={'name': 'Scrap Hub', 'latitude': 19.07, 'longitude': 72.87, 'materials': ['Paper']}).status_code == 201
    assert client.delete('/api/auth/account', headers=h, json={'password': 'wrong'}).status_code == 400
    assert client.delete('/api/auth/account', headers=h, json={'password': 'Test@1234'}).status_code == 200
    from app.models.recycling_centre import RecyclingCentre
    assert RecyclingCentre.query.filter_by(name='Scrap Hub').count() == 0  # pending suggestion removed with the account
    assert list(tmp_path.glob('*.jpg')) == []
    assert client.post('/api/auth/login', json={'email': 'gone@t.com', 'password': 'Test@1234'}).status_code == 401
    assert client.get('/api/community/posts', headers=other).json['data']['total'] == 0


def test_admin_delete_and_self_protection(client):
    a, h = _login(client, 'admin@t.com', admin=True), _login(client, 'u@t.com')
    client.post('/api/environmental/records', headers=h, json={'category': 'glass', 'weight_kg': 1})
    from app.models.user import User
    uid, aid = User.query.filter_by(email='u@t.com').first().id, User.query.filter_by(email='admin@t.com').first().id
    assert client.delete(f'/api/admin/users/{aid}', headers=a).status_code == 400
    assert client.delete(f'/api/admin/users/{uid}', headers=a).status_code == 200
    assert client.delete('/api/auth/account', headers=a, json={'password': 'Test@1234'}).status_code == 400
