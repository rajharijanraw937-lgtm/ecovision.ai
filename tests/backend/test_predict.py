"""Prediction API tests."""
import pytest
import json
import io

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
        'full_name': 'Test User', 'email': 't@t.com', 'password': 'Test@1234', 'confirm_password': 'Test@1234'
    })
    res = client.post('/api/auth/login', json={'email': 't@t.com', 'password': 'Test@1234'})
    return {'Authorization': f'Bearer {json.loads(res.data)["data"]["token"]}'}

def test_predict_no_image(client, auth_headers):
    res = client.post('/api/predict/image', headers=auth_headers)
    assert res.status_code == 400

def test_predict_invalid_extension(client, auth_headers):
    data = {'image': (io.BytesIO(b'fake'), 'test.pdf')}
    res = client.post('/api/predict/image', headers=auth_headers, data=data, content_type='multipart/form-data')
    assert res.status_code == 400

def test_get_predictions_empty(client, auth_headers):
    res = client.get('/api/predict/', headers=auth_headers)
    assert res.status_code == 200
    assert json.loads(res.data)['data']['total'] == 0

def test_predict_unauthenticated(client):
    res = client.post('/api/predict/image')
    assert res.status_code == 401
