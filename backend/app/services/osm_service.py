"""OpenStreetMap integration: Overpass queries + Nominatim geocoding.

All place data comes from live OpenStreetMap queries (Overpass API) or the
admin-curated RecyclingCentre DB table. Nothing here is invented.
"""
import time
import requests
from app.services import osm_last_good, osm_snapshot
from app.services.osm_normalize import haversine_km, normalize_element  # noqa: F401  (re-exported)

USER_AGENT = 'EcoVisionAI/1.0 (academic project)'
OVERPASS_URL = 'https://overpass-api.de/api/interpreter'
# Public instances tried in order; the main one often reports 'at capacity'. maps.mail.ru / osm.jp were unreachable from this host.
OVERPASS_URLS = [OVERPASS_URL, 'https://z.overpass-api.de/api/interpreter', 'https://lz4.overpass-api.de/api/interpreter',
                 'https://maps.mail.ru/osm/tools/overpass/api/interpreter']  # VK public mirror: up when overpass-api.de refuses

OVERPASS_TIMEOUT_QUERY = 15
OVERPASS_HTTP_TIMEOUT = 15  # mirrors are raced in parallel; must finish inside Vercel's 30 s function limit

# Simple in-memory TTL caches: key -> (expiry_ts, value)
_overpass_cache = {}
_CACHE_TTL = 600  # 10 minutes

VALID_TYPES = ('all', 'scrap', 'ewaste', 'plastic', 'paper', 'metal', 'glass', 'collection', 'battery')


class OverpassError(Exception):
    stale = None  # last good result for the same search (if any), with its age in minutes



def _cache_get(cache, key):
    entry = cache.get(key)
    if not entry:
        return None
    expiry, value = entry
    if time.time() > expiry:
        cache.pop(key, None)
        return None
    return value


def _cache_set(cache, key, value):
    cache[key] = (time.time() + _CACHE_TTL, value)


def _filters_for_type(facility_type):
    """Return list of Overpass tag-filter strings (without brackets) for a facility type."""
    scrap = ['shop=scrap_yard', 'industrial=scrap_yard']
    ewaste = ['recycling:electrical_appliances=yes', 'recycling:electronics=yes', 'recycling:batteries=yes']
    battery = ['recycling:batteries=yes']
    plastic = ['recycling:plastic=yes', 'recycling:plastic_bottles=yes', 'recycling:plastic_packaging=yes']
    paper = ['recycling:paper=yes', 'recycling:cardboard=yes']
    metal = ['recycling:scrap_metal=yes', 'recycling:cans=yes'] + scrap
    glass = ['recycling:glass=yes', 'recycling:glass_bottles=yes']
    collection = ['amenity=waste_transfer_station', 'amenity=waste_disposal']
    mapping = {
        'scrap': scrap,
        'ewaste': ewaste,
        'battery': battery,
        'plastic': plastic,
        'paper': paper,
        'metal': metal,
        'glass': glass,
        'collection': collection,
    }
    if facility_type == 'all':
        all_filters = set()
        for v in mapping.values():
            all_filters.update(v)
        all_filters.update(['amenity=recycling'])
        return list(all_filters)
    return mapping.get(facility_type, [])


def build_overpass_query(lat, lon, radius_m, facility_type):
    filters = _filters_for_type(facility_type)
    around = f'(around:{radius_m},{lat},{lon})'
    lines = []
    if facility_type == 'all':
        lines.append(f'node["amenity"="recycling"]{around};')
        lines.append(f'way["amenity"="recycling"]{around};')
        for f in filters:
            if f == 'amenity=recycling':
                continue
            k, v = f.split('=', 1)
            lines.append(f'node["{k}"="{v}"]{around};')
            lines.append(f'way["{k}"="{v}"]{around};')
    else:
        for f in filters:
            k, v = f.split('=', 1)
            lines.append(f'node["{k}"="{v}"]{around};')
            lines.append(f'way["{k}"="{v}"]{around};')
    body = '\n  '.join(lines)
    return f'[out:json][timeout:{OVERPASS_TIMEOUT_QUERY}];\n(\n  {body}\n);\nout center tags;'


def _post_overpass(url, query):
    resp = requests.post(url, data={'data': query}, headers={'User-Agent': USER_AGENT}, timeout=OVERPASS_HTTP_TIMEOUT)
    if resp.status_code in (429, 502, 503, 504):
        raise requests.HTTPError(f'{url} busy ({resp.status_code})')
    resp.raise_for_status()
    return resp.json()


def fetch_overpass(query):
    """Race all public Overpass instances and return the first good answer. Isolated for monkeypatching in tests."""
    from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FutureTimeout
    pool = ThreadPoolExecutor(max_workers=len(OVERPASS_URLS))
    futures = [pool.submit(_post_overpass, url, query) for url in OVERPASS_URLS]
    last_error = None
    try:
        for fut in as_completed(futures, timeout=OVERPASS_HTTP_TIMEOUT + 1):
            try:
                return fut.result()
            except (requests.RequestException, ValueError) as exc:
                last_error = exc
    except FutureTimeout as exc:
        last_error = requests.Timeout(f'Overpass did not answer within {OVERPASS_HTTP_TIMEOUT} s: {exc}')
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    raise last_error


def search_nearby(lat, lon, radius_km, facility_type):
    radius_m = int(radius_km * 1000)
    cache_key = (round(lat, 3), round(lon, 3), radius_m, facility_type)
    cached = _cache_get(_overpass_cache, cache_key)
    if cached is not None:
        return cached
    query = build_overpass_query(lat, lon, radius_m, facility_type)
    from flask import g, has_request_context
    try:
        # already failed, or the first call was slow, in this request: don't wait on Overpass again while widening
        if has_request_context() and (g.get('overpass_down') or time.time() - g.setdefault('overpass_t0', time.time()) > 3):
            raise OverpassError('Overpass unavailable (skipped after earlier failure in this request)')
        raw = fetch_overpass(query)
    except Exception as exc:
        if has_request_context():
            g.overpass_down = True
        err = OverpassError(str(exc))
        err.stale = osm_last_good.get(cache_key) or osm_snapshot.search(lat, lon, radius_km, _filters_for_type(facility_type))
        raise err from exc
    elements = raw.get('elements', [])
    places = []
    seen_ids = set()
    for el in elements:
        place = normalize_element(el, lat, lon)
        if place and place['id'] not in seen_ids:
            seen_ids.add(place['id'])
            places.append(place)
    _cache_set(_overpass_cache, cache_key, places)
    osm_last_good.put(cache_key, places)
    return places


# Geocoding lives in osm_geocode.py; re-exported so callers/tests keep using osm_service.*
from app.services.osm_geocode import geocode, _nominatim_cache  # noqa: E402,F401
