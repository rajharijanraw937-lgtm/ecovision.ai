"""Google Places provider: off without a key, merged + normalized with a key, failure doesn't hide other sources."""
import pytest
from app import create_app, db
from app.services import osm_service, google_places

GOOGLE_RESPONSE = {'places': [
    {'id': 'g1', 'displayName': {'text': 'Shree Kabadi Store'}, 'formattedAddress': 'Lane 4, Kothrud, Pune',
     'location': {'latitude': 18.5074, 'longitude': 73.8077}, 'nationalPhoneNumber': '098220 00000',
     'regularOpeningHours': {'weekdayDescriptions': ['Monday: 9 AM-7 PM']}, 'rating': 4.3, 'userRatingCount': 12,
     'googleMapsUri': 'https://maps.google.com/?cid=1'},
    {'id': 'far', 'displayName': {'text': 'Far away'}, 'location': {'latitude': 19.07, 'longitude': 72.87}},
]}


@pytest.fixture
def client(monkeypatch):
    app = create_app('testing')
    monkeypatch.setattr(osm_service, 'search_nearby', lambda *a: [])
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()


def test_disabled_without_key(client, monkeypatch):
    monkeypatch.delenv('GOOGLE_PLACES_API_KEY', raising=False)
    called = []
    monkeypatch.setattr(google_places, '_post', lambda *a: called.append(1))
    assert client.get('/api/places/sources').json['data']['google_places'] is False
    client.get('/api/places/nearby?lat=18.5&lon=73.8&type=scrap')
    assert called == []


def test_merges_google_results_within_radius(client, monkeypatch):
    monkeypatch.setenv('GOOGLE_PLACES_API_KEY', 'test-key')
    bodies = []
    monkeypatch.setattr(google_places, '_post', lambda body, key: bodies.append((body, key)) or GOOGLE_RESPONSE)
    d = client.get('/api/places/nearby?lat=18.5074&lon=73.8077&radius_km=5&type=scrap').json['data']
    assert [p['name'] for p in d['places']] == ['Shree Kabadi Store']
    p = d['places'][0]
    assert p['source'] == 'Google Maps' and p['rating'] == 4.3 and p['phone'] == '098220 00000' and p['facility_type'] == 'scrap'
    assert 'Google Maps' in d['source'] and bodies[0][1] == 'test-key'
    assert bodies[0][0]['locationBias']['circle']['radius'] == 5000


def test_google_failure_keeps_other_sources(client, monkeypatch):
    monkeypatch.setenv('GOOGLE_PLACES_API_KEY', 'bad')
    def boom(*a):
        raise google_places.GooglePlacesError('Google Places error 403: API key not valid')
    monkeypatch.setattr(google_places, '_post', boom)
    r = client.get('/api/places/nearby?lat=18.5&lon=73.8&type=all')
    assert r.status_code == 200 and 'Google Places unavailable' in r.json['data']['warning']
