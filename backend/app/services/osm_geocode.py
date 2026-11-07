"""Nominatim (OpenStreetMap) geocoding with a cache and the 1 request/second usage policy."""
import time
import requests

NOMINATIM_URL = 'https://nominatim.openstreetmap.org/search'
USER_AGENT = 'EcoVisionAI/1.0 (academic project)'
_CACHE_TTL = 600
_nominatim_cache = {}
_last_nominatim_call = [0.0]


def _cache_get(key):
    entry = _nominatim_cache.get(key)
    if entry and time.time() <= entry[0]:
        return entry[1]
    _nominatim_cache.pop(key, None)
    return None


def geocode(query):
    cache_key = query.strip().lower()
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached
    elapsed = time.time() - _last_nominatim_call[0]
    if elapsed < 1.0:
        time.sleep(1.0 - elapsed)
    resp = requests.get(
        NOMINATIM_URL,
        params={'q': query, 'format': 'json', 'limit': 5, 'countrycodes': 'in'},  # EcoVision targets India
        headers={'User-Agent': USER_AGENT},
        timeout=15,
    )
    _last_nominatim_call[0] = time.time()
    resp.raise_for_status()
    data = resp.json()
    results = [
        {'display_name': item.get('display_name'), 'lat': float(item['lat']), 'lon': float(item['lon'])}
        for item in data
    ]
    if not results and ',' in query:  # e.g. "Bhayandar East, Mumbai": OSM files it under Thane, so retry with the area alone
        results = geocode(query.split(',')[0])
    _nominatim_cache[cache_key] = (time.time() + _CACHE_TTL, results)
    return results
