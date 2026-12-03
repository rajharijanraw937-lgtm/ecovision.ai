"""Admin console API: permissions, user edit rules, categories/quiz CRUD, model activation, error capture, broadcast, corrections."""
import pytest
from app import create_app, db
from app.models.user import User
from app.models.prediction import Prediction
from app.models.environmental import ModelVersion

ADMIN_GETS = ['/api/admin/overview', '/api/admin/users-manage', '/api/admin/categories', '/api/admin/quiz',
              '/api/admin/predictions-manage', '/api/admin/model', '/api/admin/logs-manage', '/api/admin/broadcast/history', '/api/feedback/admin']


@pytest.fixture
def client():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(c, email, admin=False, city='Pune'):
    c.post('/api/auth/register', json={'full_name': 'Test Person', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234', 'city': city})
    if admin:
        User.query.filter_by(email=email).first().role = 'admin'
        db.session.commit()
    return {'Authorization': 'Bearer ' + c.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'}).json['data']['token']}


def _uid(email):
    return User.query.filter_by(email=email).first().id


def test_every_admin_endpoint_requires_admin(client):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    for path in ADMIN_GETS:
        assert client.get(path, headers=u).status_code == 403, path
        assert client.get(path, headers=a).status_code == 200, path


def test_user_edit_rules(client):
    a, _ = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    _login(client, 'other@t.com')
    uid = _uid('u@t.com')
    assert client.put(f'/api/admin/users-manage/{uid}', headers=a, json={'email': 'other@t.com'}).status_code == 409
    assert client.put(f'/api/admin/users-manage/{uid}', headers=a, json={'phone': 'abc'}).status_code == 422
    r = client.put(f'/api/admin/users-manage/{uid}', headers=a, json={'full_name': 'Raj H', 'phone': '7900126717', 'is_active': False})
    assert r.json['data']['profile']['phone'] == '7900126717' and r.json['data']['is_active'] is False
    assert client.post('/api/auth/login', json={'email': 'u@t.com', 'password': 'Test@1234'}).status_code == 403
    assert client.put(f"/api/admin/users-manage/{_uid('a@t.com')}", headers=a, json={'role': 'user'}).status_code == 400
    assert client.get('/api/admin/users-manage?q=raj', headers=a).json['data']['total'] == 1


def test_category_and_quiz_crud(client):
    a = _login(client, 'a@t.com', admin=True)
    cid = client.post('/api/admin/categories', headers=a, json={'name': 'Ceramic', 'display_name': 'Ceramic'}).json['data']['id']
    assert client.post('/api/admin/categories', headers=a, json={'name': 'ceramic', 'display_name': 'Dup'}).status_code == 409
    g = client.put(f'/api/admin/categories/{cid}', headers=a, json={'guide': {'preparation_steps': 'Wrap shards\n\nBin as general waste', 'region_notes': {'IN': 'Reject waste'}}}).json['data']['guide']
    assert g['preparation_steps'] == ['Wrap shards', 'Bin as general waste'] and g['region_notes'] == {'IN': 'Reject waste'}
    assert client.get('/api/recycling/guides/ceramic').status_code == 200
    assert client.delete(f'/api/admin/categories/{cid}', headers=a).status_code == 200
    assert client.post('/api/admin/quiz', headers=a, json={'question': 'Q', 'options': ['only'], 'correct_index': 0}).status_code == 422
    qid = client.post('/api/admin/quiz', headers=a, json={'question': 'Is rubber plastic?', 'options': ['Yes', 'No'], 'correct_index': 1}).json['data']['id']
    assert client.put(f'/api/admin/quiz/{qid}', headers=a, json={'question': 'Edited?', 'options': ['A', 'B', 'C'], 'correct_index': 2}).json['data']['correct_index'] == 2
    assert client.delete(f'/api/admin/quiz/{qid}', headers=a).status_code == 200


def test_model_activation_requires_file(client):
    a = _login(client, 'a@t.com', admin=True)
    mv = ModelVersion(version='9.9.9', model_path='ml/saved_models/does_not_exist.h5', is_active=False)
    db.session.add(mv); db.session.commit()
    assert client.post(f'/api/admin/model/{mv.id}/activate', headers=a).status_code == 400


def test_unexpected_errors_are_logged_and_return_json(client, monkeypatch):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    from app.services import insights_stats
    monkeypatch.setattr(insights_stats, 'summary', lambda rows: 1 / 0)
    r = client.get('/api/insights/dashboard', headers=u)
    assert r.status_code == 500 and r.json['success'] is False
    errors = client.get('/api/admin/logs-manage?kind=error', headers=a).json['data']['items']
    assert errors and 'ZeroDivisionError' in errors[0]['details']['error']


def test_broadcast_targets_city_and_corrections_alert_admins(client):
    a = _login(client, 'a@t.com', admin=True, city='Delhi')
    pune, mumbai = _login(client, 'p@t.com', city='pune'), _login(client, 'm@t.com', city='Mumbai')
    assert client.get('/api/admin/broadcast/preview?city=PUNE', headers=a).json['data']['count'] == 1
    assert client.post('/api/admin/broadcast', headers=a, json={'title': 'Drive on Sunday', 'city': 'Pune', 'link': 'http://evil'}).status_code == 422
    client.post('/api/admin/broadcast', headers=a, json={'title': 'Drive on Sunday', 'body': 'Bring dry waste', 'city': 'Pune'})
    assert client.get('/api/notifications/unread-count', headers=pune).json['data']['unread_count'] == 1
    assert client.get('/api/notifications/unread-count', headers=mumbai).json['data']['unread_count'] == 0
    p = Prediction(user_id=_uid('p@t.com'), image_filename='x', predicted_category='plastic', confidence=0.9, is_confident=True)
    db.session.add(p); db.session.commit()
    assert client.post('/api/feedback', headers=pune, json={'prediction_id': p.id, 'correct_category': 'banana'}).status_code == 422
    assert client.post('/api/feedback', headers=mumbai, json={'prediction_id': p.id, 'correct_category': 'rubber'}).status_code == 404
    r = client.post('/api/feedback', headers=pune, json={'prediction_id': p.id, 'correct_category': 'rubber', 'note': 'slipper'})
    assert r.json['data']['guide_category'] == 'rubber'
    fb = client.get('/api/feedback/admin', headers=a).json['data']
    assert fb['confusions'] == [{'predicted': 'plastic', 'actual': 'rubber', 'count': 1}]
    assert client.post(f"/api/feedback/admin/{fb['items'][0]['id']}/review", headers=a, json={'decision': 'approve'}).json['data']['status'] == 'approved'
    titles = [n['title'] for n in client.get('/api/notifications/', headers=a).json['data']['items']]
    assert 'AI correction: plastic → rubber' in titles and 'New user registered' in titles



def test_admin_csv_export_is_admin_only_and_real(client):
    u, a = _login(client, 'u@t.com'), _login(client, 'a@t.com', admin=True)
    from app import db
    from app.models.prediction import Prediction
    db.session.add(Prediction(user_id=_uid('u@t.com'), image_filename='x.jpg', predicted_category='glass', confidence=0.8735, is_confident=True, source='camera'))
    db.session.commit()
    assert client.get('/api/admin/export/predictions.csv', headers=u).status_code == 403
    r = client.get('/api/admin/export/predictions.csv', headers=a)
    lines = r.data.decode().strip().splitlines()
    assert r.mimetype == 'text/csv' and lines[0].startswith('id,created_at_ist') and len(lines) == 2
    assert ',camera,glass,87.35,True,' in lines[1]
    assert client.get('/api/admin/overview', headers=a).json['data']['series']['uncertain_30d'][-1]['count'] == 0
