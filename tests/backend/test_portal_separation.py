"""User and admin portals are separated on the server: role checks, admin blocked from user APIs, password reset flow."""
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


def _account(c, email, admin=False):
    c.post('/api/auth/register', json={'full_name': 'Port Al', 'email': email, 'password': 'Test@1234', 'confirm_password': 'Test@1234', 'role': 'admin'})
    if admin:
        User.query.filter_by(email=email).first().role = 'admin'
        db.session.commit()
    r = c.post('/api/auth/login', json={'email': email, 'password': 'Test@1234', 'portal': 'admin' if admin else 'user'})
    return {'Authorization': 'Bearer ' + r.json['data']['token']}


def test_registration_cannot_self_assign_admin(client):
    _account(client, 'u@t.com')
    assert User.query.filter_by(email='u@t.com').first().role == 'user'


def test_admin_is_blocked_from_user_apis_and_user_from_admin_apis(client):
    u, a = _account(client, 'u@t.com'), _account(client, 'a@t.com', admin=True)
    for path in ['/api/insights/dashboard', '/api/history/', '/api/environmental/impact', '/api/rewards/summary']:
        assert client.get(path, headers=u).status_code == 200, path
        r = client.get(path, headers=a)
        assert r.status_code == 403 and 'Admin Console' in r.json['message'], path
    assert client.post('/api/predict/image', headers=a).status_code == 403
    assert client.get('/api/community/challenges/', headers=a).status_code == 200  # moderation page reads the list
    assert client.post('/api/community/posts', headers=a, json={'type': 'tip', 'title': 'x', 'body': 'y'}).status_code == 403
    for path in ['/api/admin/overview', '/api/admin/users-manage', '/api/admin/settings', '/api/feedback/admin']:
        assert client.get(path, headers=a).status_code == 200, path
        assert client.get(path, headers=u).status_code == 403, path
        assert client.get(path).status_code == 401, path


def test_forgot_password_reaches_admin_and_temp_password_works(client):
    u, a = _account(client, 'u@t.com'), _account(client, 'a@t.com', admin=True)
    r1 = client.post('/api/password-reset/request', json={'email': 'u@t.com'})
    r2 = client.post('/api/password-reset/request', json={'email': 'nobody@t.com'})
    assert r1.status_code == r2.status_code == 200 and r1.json['message'] == r2.json['message']  # no account enumeration
    inbox = client.get('/api/notifications/', headers=a, query_string={'type': 'admin'}).json['data']['items']
    assert [n['body'] for n in inbox if n['title'] == 'Password reset requested'] == ['u@t.com']
    uid = User.query.filter_by(email='u@t.com').first().id
    assert client.post(f'/api/password-reset/admin/{uid}', headers=u).status_code == 403
    temp = client.post(f'/api/password-reset/admin/{uid}', headers=a).json['data']['temporary_password']
    assert client.post('/api/auth/login', json={'email': 'u@t.com', 'password': 'Test@1234', 'portal': 'user'}).status_code == 401
    assert client.post('/api/auth/login', json={'email': 'u@t.com', 'password': temp, 'portal': 'user'}).status_code == 200
    aid = User.query.filter_by(email='a@t.com').first().id
    assert client.post(f'/api/password-reset/admin/{aid}', headers=a).status_code == 403  # admins reset on the server only


def test_admin_password_cli(client):
    _account(client, 'a@t.com', admin=True)
    runner = client.application.test_cli_runner()
    out = runner.invoke(args=['reset-admin-password', 'a@t.com', '--password', 'New@Pass123'])
    assert 'Password updated' in out.output
    assert client.post('/api/auth/login', json={'email': 'a@t.com', 'password': 'New@Pass123', 'portal': 'admin'}).status_code == 200
    assert 'No administrator' in runner.invoke(args=['reset-admin-password', 'x@t.com', '--password', 'New@Pass123']).output
