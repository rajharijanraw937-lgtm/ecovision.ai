"""Slow / networked system health checks, only run when the admin opts into a deep check (?deep=1)."""
import os
import tempfile
import time

import numpy as np


def _timed(fn):
    start = time.perf_counter()
    result = fn()
    return result, round((time.perf_counter() - start) * 1000, 1)


def check_inference_test():
    from app.services import prediction_service
    import cv2
    noise = (np.random.rand(256, 256, 3) * 255).astype('uint8')
    tmp = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
    try:
        cv2.imwrite(tmp.name, noise)
        result, latency = _timed(lambda: prediction_service.classify_image(tmp.name))
        if result.get('error'):
            return {'key': 'inference_test', 'name': 'Inference test', 'status': 'down',
                    'detail': result['error'], 'latency_ms': latency}
        return {'key': 'inference_test', 'name': 'Inference test', 'status': 'ok',
                'detail': f"Classified as {result.get('category')}", 'latency_ms': latency}
    except Exception as e:
        return {'key': 'inference_test', 'name': 'Inference test', 'status': 'down', 'detail': str(e)[:200], 'latency_ms': None}
    finally:
        os.unlink(tmp.name)


def _external_check(key, name, fn):
    try:
        status_code, latency = _timed(fn)
        if status_code == 200:
            return {'key': key, 'name': name, 'status': 'ok', 'detail': f'HTTP {status_code}', 'latency_ms': latency}
        return {'key': key, 'name': name, 'status': 'degraded', 'detail': f'HTTP {status_code}', 'latency_ms': latency}
    except Exception as e:
        return {'key': key, 'name': name, 'status': 'down', 'detail': str(e)[:200], 'latency_ms': None}


def check_overpass():
    """A tiny real query through the app's own failover list (the /api/status page itself answers 406/502 unreliably)."""
    from app.services import osm_service

    def probe():
        osm_service.fetch_overpass('[out:json][timeout:10];node(around:50,19.076,72.8777)["amenity"="recycling"];out ids;')
        return 200
    return _external_check('overpass', 'OpenStreetMap Overpass (map places)', probe)


def check_nominatim():
    import requests
    from app.services.osm_service import USER_AGENT
    return _external_check('nominatim', 'Nominatim geocoder', lambda: requests.get(
        'https://nominatim.openstreetmap.org/status?format=json', timeout=6, headers={'User-Agent': USER_AGENT}).status_code)


DEEP_CHECKS = [check_inference_test, check_overpass, check_nominatim]
