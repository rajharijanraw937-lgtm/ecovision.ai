"""Empty material search widens: larger radius, then general recycling centres/scrap dealers, with an honest note."""
import pytest
from app import create_app, db
from app.services import osm_service

PLACE = lambda n, d: {'id': f'osm-{n}', 'name': f'Centre {n}', 'lat': 19.0, 'lon': 72.8, 'distance_km': d}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv('GOOGLE_PLACES_API_KEY', raising=False)
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def test_plastic_falls_back_to_general_centres(client, monkeypatch):
    calls = []
    def fake(lat, lon, r, t):
        calls.append((r, t))
        return [PLACE(i, r - i) for i in range(3)] if (t, r) == ('all', 10) else []
    monkeypatch.setattr(osm_service, 'search_nearby', fake)
    d = client.get('/api/places/nearby?lat=19.07&lon=72.87&radius_km=5&type=plastic').json['data']
    assert len(d['places']) == 3
    assert 'not tagged' not in d['warning'] and 'tagged for plastic' in d['warning'] and 'within 10 km' in d['warning']
    assert calls[:3] == [(5, 'plastic'), (10, 'plastic'), (25, 'plastic')]


def test_no_fallback_when_results_exist(client, monkeypatch):
    monkeypatch.setattr(osm_service, 'search_nearby', lambda *a: [PLACE(1, 1.0)])
    d = client.get('/api/places/nearby?lat=19.07&lon=72.87&radius_km=5&type=plastic').json['data']
    assert len(d['places']) == 1 and d['warning'] is None


def test_still_empty_keeps_message(client, monkeypatch):
    monkeypatch.setattr(osm_service, 'search_nearby', lambda *a: [])
    r = client.get('/api/places/nearby?lat=19.07&lon=72.87&radius_km=5&type=glass').json
    assert r['data']['places'] == [] and 'No recycling facilities' in r['message']
