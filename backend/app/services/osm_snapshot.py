"""Bundled OpenStreetMap snapshot of Indian recycling places, used when every public Overpass server is too slow.

Dense cities (e.g. Mumbai) routinely take 35-40 s on public Overpass, beyond serverless time limits.
ponytail: static file refreshed by hand (see fetched_at); rebuild it with the same Overpass filters to update.
"""
import json
import os
from datetime import date

from app.services.osm_normalize import normalize_element

_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'osm_india_snapshot.json')
_data = None


def _load():
    global _data
    if _data is None:
        try:
            with open(_FILE) as fh:
                _data = json.load(fh)
        except (OSError, ValueError):
            _data = {'elements': [], 'fetched_at': date.today().isoformat()}
    return _data


def search(lat, lon, radius_km, filters):
    """(places, age_minutes) for elements matching any 'key=value' filter within radius; None outside India."""
    if not (6 <= lat <= 37.5 and 68 <= lon <= 97.5):
        return None
    data = _load()
    wanted = [f.split('=', 1) for f in filters]
    places = []
    for el in data['elements']:
        tags = el.get('tags') or {}
        if not any(tags.get(k) == v for k, v in wanted):
            continue
        place = normalize_element(el, lat, lon)
        if place and place['distance_km'] <= radius_km:
            places.append(place)
    age_days = (date.today() - date.fromisoformat(data['fetched_at'])).days
    return sorted(places, key=lambda p: p['distance_km']), max(age_days, 0) * 1440
