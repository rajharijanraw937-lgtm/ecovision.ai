"""Admin System Health API: real checks (DB, model, storage) plus an optional deep mode (inference + external)."""
import pytest
from app import create_app, db
from app.models.user import User
from app.models.activity_log import ActivityLog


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


def test_requires_admin(client):
    a, u = _login(client, 'a@t.com', admin=True), _login(client, 'u@t.com')
    assert client.get('/api/admin/health').status_code == 401
    assert client.get('/api/admin/health', headers=u).status_code == 403
    assert client.get('/api/admin/health', headers=a).status_code == 200


def test_database_ok_and_model_file_down_and_google_not_configured(client):
    a = _login(client, 'a@t.com', admin=True)
    checks = {c['key']: c for c in client.get('/api/admin/health', headers=a).json['data']['checks']}
    assert checks['database']['status'] == 'ok'
    assert checks['model_file']['status'] == 'down'
    assert checks['google_places']['status'] == 'not_configured'
    assert checks['api']['status'] == 'ok'


def test_recent_errors_counts_seeded_system_error(client):
    a = _login(client, 'a@t.com', admin=True)
    db.session.add(ActivityLog(action='system_error', resource_type='/api/x', details={'path': '/api/x', 'error': 'Boom'}))
    db.session.commit()
    checks = {c['key']: c for c in client.get('/api/admin/health', headers=a).json['data']['checks']}
    assert checks['recent_errors']['status'] == 'degraded'
    assert '1 in last 24h' in checks['recent_errors']['detail']
    assert checks['recent_errors']['latest'][0]['error'] == 'Boom'


def test_deep_mode_runs_inference_and_external_checks(client, monkeypatch):
    a = _login(client, 'a@t.com', admin=True)
    from app.services import health_checks_deep
    monkeypatch.setattr(health_checks_deep, 'check_inference_test', lambda: {
        'key': 'inference_test', 'name': 'Inference test', 'status': 'ok', 'detail': 'Classified as plastic', 'latency_ms': 12.3})

    class FakeResp:
        status_code = 200

    monkeypatch.setattr('requests.get', lambda *a, **k: FakeResp())
    from app.services import osm_service
    monkeypatch.setattr(osm_service, 'fetch_overpass', lambda q: {'elements': []})  # no real network in tests
    monkeypatch.setattr(health_checks_deep, 'DEEP_CHECKS',
                         [health_checks_deep.check_inference_test, health_checks_deep.check_overpass, health_checks_deep.check_nominatim])

    r = client.get('/api/admin/health?deep=1', headers=a)
    checks = {c['key']: c for c in r.json['data']['checks']}
    assert checks['inference_test']['status'] == 'ok'
    assert checks['overpass']['status'] == 'ok'
    assert checks['nominatim']['status'] == 'ok'


def test_deep_mode_reports_overpass_down_when_all_mirrors_fail(client, monkeypatch):
    a = _login(client, 'a@t.com', admin=True)
    from app.services import health_checks_deep, osm_service

    def boom(q):
        raise RuntimeError('all Overpass mirrors refused')
    monkeypatch.setattr(osm_service, 'fetch_overpass', boom)
    monkeypatch.setattr(health_checks_deep, 'DEEP_CHECKS', [health_checks_deep.check_overpass])
    r = client.get('/api/admin/health?deep=1', headers=a).json['data']
    c = {x['key']: x for x in r['checks']}['overpass']
    assert c['status'] == 'down' and 'refused' in c['detail'] and r['overall'] != 'ok'
