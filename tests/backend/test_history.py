"""History API: filters, ownership (incl. image), weight validation, clear-all confirmation."""
import io
import json
import numpy as np
import cv2
import pytest
from app import create_app, db
from app.models.prediction import Prediction


@pytest.fixture
def client(tmp_path):
    app = create_app('testing')
    app.config['UPLOAD_FOLDER'] = str(tmp_path)
    with app.app_context():
        db.create_all()
        c = app.test_client()
        c.tmp = tmp_path
        yield c
        db.drop_all()


def _user(client, email):
    client.post('/api/auth/register', json={'full_name': 'Test User', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234'})
    r = client.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'})
    return {'Authorization': f"Bearer {r.json['data']['token']}"}, r.json['data']['user']['id']


def _pred(uid, cat, conf, path=None):
    p = Prediction(user_id=uid, image_filename='x.jpg', image_path=path, predicted_category=cat, confidence=conf, top_predictions=[], is_confident=conf >= 0.5)
    db.session.add(p)
    db.session.commit()
    return p.id


def test_filters_sort_and_status(client):
    h, uid = _user(client, 'a@t.com')
    _pred(uid, 'plastic', 0.9); _pred(uid, 'battery', 0.7); _pred(uid, 'trash', 0.95)
    items = client.get('/api/history/?sort=confidence', headers=h).json['data']['items']
    assert [i['predicted_category'] for i in items] == ['trash', 'plastic', 'battery']
    assert {i['predicted_category']: i['status'] for i in items} == {'trash': 'non_recyclable', 'plastic': 'recyclable', 'battery': 'special'}
    assert client.get('/api/history/?category=battery', headers=h).json['data']['total'] == 1
    assert client.get('/api/history/?search=plas', headers=h).json['data']['total'] == 1


def test_other_users_records_and_images_are_404(client):
    img = client.tmp / 'a.jpg'
    cv2.imwrite(str(img), np.zeros((8, 8, 3), np.uint8))
    ha, uida = _user(client, 'a@t.com')
    hb, _ = _user(client, 'b@t.com')
    pid = _pred(uida, 'glass', 0.9, str(img))
    assert client.get(f'/api/history/{pid}/image', headers=ha).status_code == 200
    for path in (f'/api/history/{pid}', f'/api/history/{pid}/image'):
        assert client.get(path, headers=hb).status_code == 404
    assert client.delete(f'/api/history/{pid}', headers=hb).status_code == 404


def test_weight_validation(client):
    h, uid = _user(client, 'a@t.com')
    pid = _pred(uid, 'paper', 0.9)
    assert client.put(f'/api/history/{pid}/weight', headers=h, json={'weight_kg': 'abc'}).status_code == 422
    assert client.put(f'/api/history/{pid}/weight', headers=h, json={'weight_kg': -1}).status_code == 422
    assert client.put(f'/api/history/{pid}/weight', headers=h, json={'weight_kg': 0.75}).json['data']['weight_kg'] == 0.75


def test_clear_all_requires_confirm(client):
    h, uid = _user(client, 'a@t.com')
    _pred(uid, 'paper', 0.9); _pred(uid, 'metal', 0.9)
    assert client.delete('/api/history/', headers=h).status_code == 400
    assert client.delete('/api/history/', headers=h, json={'confirm': True}).status_code == 200
    assert client.get('/api/history/', headers=h).json['data']['total'] == 0
