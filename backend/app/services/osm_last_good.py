"""Last successful Overpass result per search, kept on disk so the map still works while public servers are down.

ponytail: single-process JSON file capped at 300 searches — move to Redis/DB if running multiple workers.
"""
import json
import os
import time

_FILE = os.path.join(os.path.dirname(__file__), '..', '..', 'instance', 'overpass_last_good.json')
_MAX = 300
try:
    with open(_FILE) as fh:
        _saved = {tuple(json.loads(k)): tuple(v) for k, v in json.load(fh).items()}
except (OSError, ValueError):
    _saved = {}


def get(key):
    """(places, age_minutes) or None."""
    if key not in _saved:
        return None
    ts, places = _saved[key]
    return places, int((time.time() - ts) // 60)


def put(key, places):
    if len(_saved) >= _MAX and key not in _saved:
        _saved.pop(next(iter(_saved)))
    _saved[key] = (time.time(), places)
    try:
        os.makedirs(os.path.dirname(_FILE), exist_ok=True)
        with open(_FILE, 'w') as fh:
            json.dump({json.dumps(list(k)): v for k, v in _saved.items()}, fh)
    except OSError:
        pass


def clear():
    _saved.clear()
