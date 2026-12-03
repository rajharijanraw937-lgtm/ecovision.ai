"""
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


def test_nearby_invalid_type_returns_400(client):
    res = client.get(f'/api/places/nearby?lat={PUNE_LAT}&lon={PUNE_LON}&type=bogus')
    assert res.status_code == 400
    assert json.loads(res.data)['success'] is False


def test_nearby_missing_coords_returns_400(client):
    res = client.get('/api/places/nearby')
    assert res.status_code == 400


def test_nearby_success_normalizes_and_sorts_by_distance(client, monkeypatch):
    monkeypatch.setattr(osm_service, 'fetch_overpass', lambda query: FAKE_OVERPASS_RESPONSE)
    res = client.get(f'/api/places/nearby?lat={PUNE_LAT}&lon={PUNE_LON}&radius_km=5&type=all')
    assert res.status_code == 200
    data = json.loads(res.data)['data']
    places = data['places']
    assert data['source'].startswith('OpenStreetMap (ODbL)')
    assert len(places) == 3
    # sorted by ascending distance
    distances = [p['distance_km'] for p in places]
    assert distances == sorted(distances)
    named = next(p for p in places if p['name'] == 'Pune Scrap Traders')
    assert named['phone'] == '+91 9876543210'
    assert named['verified'] is False
    unnamed = next(p for p in places if p['id'] == 'osm:node/1002')
    assert unnamed['name_missing'] is True
    assert unnamed['name'] == 'Recycling point (unnamed)'
    way_place = next(p for p in places if p['id'] == 'osm:way/2001')
    assert way_place['lat'] == 18.5100 and way_place['lon'] == 73.8500
    assert way_place['address'] == 'MG Road'


def test_nearby_radius_is_capped(client, monkeypatch):
    captured = {}

    def fake_search(lat, lon, radius_km, facility_type):
        captured['radius_km'] = radius_km
        return []

    monkeypatch.setattr(osm_service, 'search_nearby', fake_search)
    client.get(f'/api/places/nearby?lat={PUNE_LAT}&lon={PUNE_LON}&radius_km=999&type=all')
    assert captured['radius_km'] == 25


def test_nearby_overpass_failure_returns_502(client, monkeypatch):
    def raise_error(query):
        raise Exception('timeout')

    osm_service.osm_last_good.clear()  # no saved result -> must be a clean 502
    monkeypatch.setattr(osm_service.osm_snapshot, 'search', lambda *a: None)
    monkeypatch.setattr(osm_service, 'fetch_overpass', raise_error)
    res = client.get(f'/api/places/nearby?lat={PUNE_LAT}&lon={PUNE_LON}')
    assert res.status_code == 502
    assert json.loads(res.data)['success'] is False


def test_nearby_overpass_failure_uses_bundled_snapshot(client, monkeypatch):
    calls = []

    def raise_error(query):
        calls.append(query)
        raise Exception('timeout')

    osm_service.osm_last_good.clear()
    monkeypatch.setattr(osm_service, 'fetch_overpass', raise_error)
    res = client.get('/api/places/nearby?lat=19.076&lon=72.877&type=plastic')  # Mumbai
    body = json.loads(res.data)
    assert res.status_code == 200
    assert body['data']['places']
    assert 'saved OpenStreetMap results' in body['data']['warning']
    assert len(calls) == 1  # widening must not wait on Overpass again in the same request


def test_nearby_empty_result_has_clear_message(client, monkeypatch):
    monkeypatch.setattr(osm_service, 'fetch_overpass', lambda query: {'elements': []})
    res = client.get(f'/api/places/nearby?lat={PUNE_LAT}&lon={PUNE_LON}&radius_km=2')
    data = json.loads(res.data)
    assert data['success'] is True
    assert data['data']['places'] == []
    assert 'No recycling facilities found' in data['message']


def test_nearby_merges_db_centre(client, monkeypatch, app):
    from app import db
    from app.models.recycling_centre import RecyclingCentre

    with app.app_context():
        centre = RecyclingCentre(
            name='EcoVision Partner Centre', address='Some address', city='Pune',
            latitude=18.5205, longitude=73.8568, is_verified=True, data_source='admin',
        )
        db.session.add(centre)
        db.session.commit()

    monkeypatch.setattr(osm_service, 'fetch_overpass', lambda query: {'elements': []})
    res = client.get(f'/api/places/nearby?lat={PUNE_LAT}&lon={PUNE_LON}&radius_km=5')
    data = json.loads(res.data)['data']
    assert len(data['places']) == 1
    place = data['places'][0]
    assert place['source'] == 'EcoVision admin'
    assert place['verified'] is True
    assert place['name'] == 'EcoVision Partner Centre'


def test_overpass_failure_serves_last_good_result(monkeypatch):
    from app.services import osm_service
    calls = {'n': 0}

    def fake(q):
        calls['n'] += 1
        if calls['n'] > 1:
            raise RuntimeError('busy')
        return {'elements': [{'type': 'node', 'id': 1, 'lat': 19.0761, 'lon': 72.8778, 'tags': {'name': 'Kabadi', 'craft': 'scrap'}}]}
    monkeypatch.setattr(osm_service, 'fetch_overpass', fake)
    first = osm_service.search_nearby(19.5, 73.5, 5, 'all')
    osm_service._overpass_cache.clear()
    try:
        osm_service.search_nearby(19.5, 73.5, 5, 'all')
        assert False, 'should raise'
    except osm_service.OverpassError as e:
        assert e.stale[0] == first and e.stale[1] == 0
