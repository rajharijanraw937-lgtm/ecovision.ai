"""Security checks: upload content validation, auth required, role checks, cross-user isolation, SQL-injection-shaped input."""
import io
import os
import cv2
import numpy as np
import pytest
from app import create_app, db
import app.routes.predict as predict_routes


@pytest.fixture
def client(tmp_path, monkeypatch):
    app = create_app('testing')
    app.config['UPLOAD_FOLDER'] = str(tmp_path)
    monkeypatch.setattr(predict_routes, 'classify_image', lambda p: {'category': 'paper', 'confidence': 0.9, 'is_confident': True, 'top_predictions': [], 'recycling_tip': ''})
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(c, email):
    c.post('/api/auth/register', json={'full_name': 'Sec User', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    return {'Authorization': 'Bearer ' + c.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'}).json['data']['token']}


def _jpg(w=200, h=200):
    ok, buf = cv2.imencode('.jpg', np.full((h, w, 3), 128, np.uint8))
    return io.BytesIO(buf.tobytes())


@pytest.mark.parametrize('payload,name', [(b'MZ\x90\x00 not an image', 'evil.jpg'), (b'<script>alert(1)</script>', 'x.png'), (b'%PDF-1.4', 'doc.webp')])
def test_fake_images_are_rejected_and_not_kept(client, tmp_path, payload, name):
    h = _login(client, 'a@t.com')
    r = client.post('/api/predict/image', headers=h, data={'image': (io.BytesIO(payload), name)}, content_type='multipart/form-data')
    assert r.status_code == 400 and 'not a valid image' in r.json['message']
    assert os.listdir(tmp_path) == []


def test_wrong_extension_tiny_image_and_valid_image(client):
    h = _login(client, 'a@t.com')
    assert client.post('/api/predict/image', headers=h, data={'image': (_jpg(), 'a.gif')}, content_type='multipart/form-data').status_code == 400
    assert 'too small' in client.post('/api/predict/image', headers=h, data={'image': (_jpg(16, 16), 'a.jpg')}, content_type='multipart/form-data').json['message']
    assert client.post('/api/predict/image', headers=h, data={'image': (_jpg(), 'a.jpg')}, content_type='multipart/form-data').status_code == 201
    assert client.post('/api/predict/frame', headers=h, data={'frame': (io.BytesIO(b'garbage'), 'f.jpg')}, content_type='multipart/form-data').status_code == 400


def test_auth_required_and_user_isolation(client):
    for path in ['/api/history/', '/api/insights/dashboard', '/api/environmental/impact', '/api/admin/overview']:
        assert client.get(path).status_code == 401, path
    a, b = _login(client, 'a@t.com'), _login(client, 'b@t.com')
    pid = client.post('/api/predict/image', headers=a, data={'image': (_jpg(), 'a.jpg')}, content_type='multipart/form-data').json['data']['id']
    assert client.get(f'/api/history/{pid}', headers=b).status_code == 404
    assert client.get(f'/api/history/{pid}/image', headers=b).status_code == 404
    assert client.get('/api/history/', headers=b).json['data']['total'] == 0
    assert client.get('/api/admin/users', headers=a).status_code == 403
    assert client.get('/api/history/', headers={'Authorization': 'Bearer forged.token.value'}).status_code in (401, 422)


def test_injection_shaped_input_is_treated_as_text(client):
    h = _login(client, 'a@t.com')
    r = client.get("/api/history/?search=' OR 1=1 --&category=paper' --", headers=h)
    assert r.status_code == 200 and r.json['data']['total'] == 0
    assert client.post('/api/auth/login', json={'email': "' OR '1'='1", 'password': "' OR '1'='1"}).status_code in (400, 401)


def test_history_shows_correction_status(client):
    a = _login(client, 'a@t.com')
    pid = client.post('/api/predict/image', headers=a, data={'image': (_jpg(), 'a.jpg')}, content_type='multipart/form-data').json['data']['id']
    assert client.get('/api/history/', headers=a).json['data']['items'][0]['correction'] is None
    client.post('/api/feedback', headers=a, json={'prediction_id': pid, 'correct_category': 'glass'})
    assert client.get('/api/history/', headers=a).json['data']['items'][0]['correction'] == {'category': 'glass', 'status': 'new'}


def test_separate_user_and_admin_login(client):
    from app.models.user import User
    client.post('/api/auth/register', json={'full_name': 'Adm In', 'email': 'adm@t.com', 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    User.query.filter_by(email='adm@t.com').first().role = 'admin'
    db.session.commit()
    client.post('/api/auth/register', json={'full_name': 'Us Er', 'email': 'usr@t.com', 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    login = lambda e, portal: client.post('/api/auth/login', json={'email': e, 'password': 'Test@1234', 'portal': portal})  # noqa: E731
    assert login('usr@t.com', 'user').status_code == 200
    assert login('adm@t.com', 'admin').status_code == 200
    r = login('usr@t.com', 'admin')
    assert r.status_code == 403 and 'administrators only' in r.json['message']
    r = login('adm@t.com', 'user')
    assert r.status_code == 403 and 'choose Admin Login' in r.json['message']
    assert login('adm@t.com', 'admin').json['data']['user']['role'] == 'admin'
    assert client.post('/api/auth/login', json={'email': 'usr@t.com', 'password': 'wrong', 'portal': 'admin'}).status_code == 401  # no role leak before password check
