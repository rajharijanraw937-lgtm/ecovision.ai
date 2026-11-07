"""Geocoding endpoint tests. 
Tests for /api/places endpoints. Network calls (Overpass/Nominatim) are
monkeypatched for determinism.
Run with: cd backend && python3 -m pytest ../tests/backend -q
"""
import json
import pytest
from app.services import osm_service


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
    osm_service._overpass_cache.clear()
    osm_service._nominatim_cache.clear()
    return app.test_client()


PUNE_LAT, PUNE_LON = 18.5204, 73.8567

FAKE_OVERPASS_RESPONSE = {
    'elements': [
        {
            'type': 'node', 'id': 1001,
            'lat': 18.5210, 'lon': 73.8570,
            'tags': {'name': 'Pune Scrap Traders', 'shop': 'scrap_yard', 'phone': '+91 9876543210'},
        },
        {
            'type': 'node', 'id': 1002,
            'lat': 18.5300, 'lon': 73.8600,
            'tags': {'amenity': 'recycling', 'recycling:plastic': 'yes'},
        },
        {
            'type': 'way', 'id': 2001,
            'center': {'lat': 18.5100, 'lon': 73.8500},
            'tags': {'amenity': 'recycling', 'recycling:glass': 'yes', 'addr:street': 'MG Road'},
        },
    ]
}



def test_geocode_requires_query(client):
    res = client.get('/api/places/geocode')
    assert res.status_code == 400


def test_geocode_success(client, monkeypatch):
    monkeypatch.setattr(
        osm_service, 'geocode',
        lambda q: [{'display_name': 'Pune, Maharashtra, India', 'lat': 18.5204, 'lon': 73.8567}],
    )
    res = client.get('/api/places/geocode?q=Pune')
    assert res.status_code == 200
    data = json.loads(res.data)['data']
    assert data[0]['display_name'] == 'Pune, Maharashtra, India'


def test_geocode_failure_returns_502(client, monkeypatch):
    def raise_error(q):
        raise Exception('network down')

    monkeypatch.setattr(osm_service, 'geocode', raise_error)
    res = client.get('/api/places/geocode?q=Pune')
    assert res.status_code == 502
