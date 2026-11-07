"""Recycling centre API tests."""
import pytest
import json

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

def test_get_centres_empty(client):
    res = client.get('/api/centres/')
    assert res.status_code == 200
    assert json.loads(res.data)['data']['total'] == 0

def test_nearby_missing_params(client):
    res = client.get('/api/centres/nearby')
    assert res.status_code == 400

def test_nearby_no_results(client):
    res = client.get('/api/centres/nearby?lat=-33.8688&lon=151.2093')
    assert res.status_code == 200
    assert json.loads(res.data)['data'] == []

def test_recycling_guides(client):
    res = client.get('/api/recycling/guides')
    assert res.status_code == 200
