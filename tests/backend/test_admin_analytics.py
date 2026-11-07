"""Admin Analytics & Reports: bucketed series, validation, admin-only access, CSV exports — all from seeded DB rows."""
import pytest
from datetime import datetime
from app import create_app, db
from app.models.user import User
from app.models.prediction import Prediction
from app.models.environmental import EnvironmentalRecord


@pytest.fixture
def client():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def _login(c, email, admin=False):
    c.post('/api/auth/register', json={'full_name': 'Test Person', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234', 'city': 'Pune'})
    if admin:
        User.query.filter_by(email=email).first().role = 'admin'
        db.session.commit()
    return {'Authorization': 'Bearer ' + c.post('/api/auth/login', json={'email': email, 'password': 'Test@1234'}).json['data']['token']}


def _uid(email):
    return User.query.filter_by(email=email).first().id


def _pred(uid, dt, is_confident=True, source='upload', weight_kg=0.0, category='plastic'):
    db.session.add(Prediction(user_id=uid, image_filename='x.jpg', predicted_category=category,
                               confidence=0.9 if is_confident else 0.3, is_confident=is_confident,
                               source=source, weight_kg=weight_kg, created_at=dt))


def test_admin_only(client):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    assert client.get('/api/admin/analytics', headers=u).status_code == 403
    assert client.get('/api/admin/analytics', headers=a).status_code == 200


def test_validation_errors(client):
    a = _login(client, 'a@t.com', admin=True)
    assert client.get('/api/admin/analytics?from=bad-date', headers=a).status_code == 422
    assert client.get('/api/admin/analytics?from=2024-02-01&to=2024-01-01', headers=a).status_code == 422
    assert client.get('/api/admin/analytics?from=2020-01-01&to=2024-01-01', headers=a).status_code == 422
    assert client.get('/api/admin/analytics?granularity=hour', headers=a).status_code == 422


def test_day_bucket_counts(client):
    a = _login(client, 'a@t.com', admin=True)
    uid = _uid('a@t.com')
    _pred(uid, datetime(2024, 1, 1, 10), is_confident=True, source='upload', weight_kg=2.0)
    _pred(uid, datetime(2024, 1, 1, 12), is_confident=False, source='camera')
    _pred(uid, datetime(2024, 1, 2, 9), is_confident=True)
    db.session.add(EnvironmentalRecord(user_id=uid, category='glass', weight_kg=1.5, recorded_at=datetime(2024, 1, 1, 8)))
    db.session.commit()

    r = client.get('/api/admin/analytics?from=2024-01-01&to=2024-01-02&granularity=day', headers=a)
    assert r.status_code == 200
    data = r.json['data']
    assert data['range'] == {'from': '2024-01-01', 'to': '2024-01-02'}
    series = {s['period']: s for s in data['series']}
    assert series['2024-01-01']['predictions'] == 2
    assert series['2024-01-01']['uncertain'] == 1
    assert round(series['2024-01-01']['recycled_kg'], 2) == 3.5  # 2.0 confident pred + 1.5 logged record
    assert series['2024-01-02']['predictions'] == 1
    assert series['2024-01-02']['uncertain'] == 0
    assert data['totals']['predictions'] == 3
    assert data['totals']['uncertain'] == 1
    assert data['totals']['uncertain_rate'] == round(100 / 3, 1)
    assert data['active_users'] == 1
    assert {c['category'] for c in data['top_categories']} == {'plastic'}
    assert sum(s['count'] for s in data['sources']) == 3


def test_week_bucket_counts(client):
    a = _login(client, 'a@t.com', admin=True)
    uid = _uid('a@t.com')
    _pred(uid, datetime(2024, 1, 1, 10))  # Monday
    _pred(uid, datetime(2024, 1, 3, 10))  # Wednesday, same week
    _pred(uid, datetime(2024, 1, 8, 10))  # next Monday, new week
    db.session.commit()

    r = client.get('/api/admin/analytics?from=2024-01-01&to=2024-01-08&granularity=week', headers=a)
    assert r.status_code == 200
    series = {s['period']: s for s in r.json['data']['series']}
    assert series['2024-01-01']['predictions'] == 2
    assert series['2024-01-08']['predictions'] == 1


def test_month_bucket_counts(client):
    a = _login(client, 'a@t.com', admin=True)
    uid = _uid('a@t.com')
    _pred(uid, datetime(2024, 1, 15, 10))
    _pred(uid, datetime(2024, 1, 20, 10))
    _pred(uid, datetime(2024, 2, 5, 10))
    db.session.add(User(email='b@t.com', password_hash='x', created_at=datetime(2024, 2, 1)))
    db.session.commit()

    r = client.get('/api/admin/analytics?from=2024-01-01&to=2024-02-28&granularity=month', headers=a)
    assert r.status_code == 200
    series = {s['period']: s for s in r.json['data']['series']}
    assert series['2024-01']['predictions'] == 2
    assert series['2024-02']['predictions'] == 1
    assert series['2024-02']['signups'] == 1


def test_predictions_csv_with_range(client):
    a = _login(client, 'a@t.com', admin=True)
    uid = _uid('a@t.com')
    _pred(uid, datetime(2024, 1, 1, 10))
    _pred(uid, datetime(2024, 3, 1, 10))
    db.session.commit()

    r = client.get('/api/admin/export/predictions.csv?from=2024-01-01&to=2024-01-02', headers=a)
    assert r.status_code == 200
    body = r.data.decode()
    lines = [l for l in body.strip().split('\n') if l]
    assert len(lines) == 2  # header + 1 matching row
    assert '2024-01-01' in lines[1]

    bad = client.get('/api/admin/export/predictions.csv?from=nope', headers=a)
    assert bad.status_code == 422


def test_analytics_csv(client):
    a = _login(client, 'a@t.com', admin=True)
    uid = _uid('a@t.com')
    _pred(uid, datetime(2024, 1, 1, 10))
    _pred(uid, datetime(2024, 1, 1, 11), is_confident=False)
    db.session.commit()

    r = client.get('/api/admin/export/analytics.csv?from=2024-01-01&to=2024-01-01&granularity=day', headers=a)
    assert r.status_code == 200
    lines = [l.rstrip('\r') for l in r.data.decode().strip().split('\n')]
    assert lines[0] == 'period,predictions,uncertain,signups,recycled_kg'
    assert lines[1] == '2024-01-01,2,1,0,0.0'
