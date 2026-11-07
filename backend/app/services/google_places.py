"""Optional Google Places (New) provider — active only when GOOGLE_PLACES_API_KEY is set.

API: POST https://places.googleapis.com/v1/places:searchText with X-Goog-Api-Key + X-Goog-FieldMask headers.
Results are not stored (Google terms restrict caching place content); only shown live with attribution.
"""
import os
import requests
from app.services.osm_normalize import haversine_km

URL = 'https://places.googleapis.com/v1/places:searchText'
FIELDS = ','.join(f'places.{f}' for f in (
    'id', 'displayName', 'formattedAddress', 'location', 'nationalPhoneNumber', 'internationalPhoneNumber',
    'regularOpeningHours.weekdayDescriptions', 'rating', 'userRatingCount', 'googleMapsUri', 'websiteUri'))
QUERIES = {
    'all': ['recycling centre', 'scrap dealer kabadiwala'], 'scrap': ['scrap dealer kabadiwala', 'scrap yard'],
    'ewaste': ['e-waste recycling collection centre'], 'battery': ['battery recycling e-waste collection'],
    'plastic': ['plastic recycling'], 'paper': ['paper recycling waste paper dealer'], 'metal': ['metal scrap dealer'],
    'glass': ['glass bottle recycling'], 'collection': ['waste collection centre'],
}
TYPE_FOR_QUERY = {'scrap': 'scrap', 'kabadiwala': 'scrap', 'e-waste': 'ewaste', 'battery': 'ewaste'}


class GooglePlacesError(Exception):
    pass


def api_key():
    return os.environ.get('GOOGLE_PLACES_API_KEY') or None


def _post(body, key):
    """HTTP call, isolated for monkeypatching in tests."""
    resp = requests.post(URL, json=body, timeout=15, headers={
        'Content-Type': 'application/json', 'X-Goog-Api-Key': key, 'X-Goog-FieldMask': FIELDS})
    if resp.status_code != 200:
        raise GooglePlacesError(f'Google Places error {resp.status_code}: {resp.text[:200]}')
    return resp.json()


def _normalize(p, lat, lon, query):
    loc = p.get('location') or {}
    plat, plon = loc.get('latitude'), loc.get('longitude')
    if plat is None or plon is None:
        return None
    ftype = next((t for word, t in TYPE_FOR_QUERY.items() if word in query), 'recycling')
    return {
        'id': f"google:{p.get('id')}", 'name': (p.get('displayName') or {}).get('text') or 'Unnamed place',
        'name_missing': not (p.get('displayName') or {}).get('text'), 'lat': plat, 'lon': plon,
        'distance_km': round(haversine_km(lat, lon, plat, plon), 2), 'address': p.get('formattedAddress'),
        'phone': p.get('nationalPhoneNumber') or p.get('internationalPhoneNumber'),
        'opening_hours': '; '.join((p.get('regularOpeningHours') or {}).get('weekdayDescriptions') or []) or None,
        'website': p.get('websiteUri'), 'accepted_materials': [], 'facility_type': ftype,
        'osm_url': p.get('googleMapsUri'), 'rating': p.get('rating'), 'rating_count': p.get('userRatingCount'),
        'source': 'Google Maps', 'verified': False,
    }


def search_nearby(lat, lon, radius_km, facility_type):
    key = api_key()
    if not key:
        return []
    out, seen = [], set()
    for query in QUERIES.get(facility_type, QUERIES['all']):
        body = {'textQuery': query, 'maxResultCount': 20,
                'locationBias': {'circle': {'center': {'latitude': lat, 'longitude': lon}, 'radius': min(radius_km * 1000, 50000.0)}}}
        for p in _post(body, key).get('places', []):
            place = _normalize(p, lat, lon, query)
            if place and place['id'] not in seen and place['distance_km'] <= radius_km:
                seen.add(place['id'])
                out.append(place)
    return out
