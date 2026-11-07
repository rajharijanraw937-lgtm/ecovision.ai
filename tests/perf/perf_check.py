"""Measure real latency of the running backend and write docs/test-results/performance.json.

Usage (backend running):  python3 tests/perf/perf_check.py [--base http://localhost:5000]
Creates one throw-away user (perf<ts>@test.com) and deletes it afterwards. Numbers are wall-clock on THIS machine.
"""
import argparse
import json
import os
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SAMPLE = os.path.join(ROOT, 'ml', 'datasets', 'merged_v3', 'plastic')


def stats(ms):
    ms = sorted(ms)
    return {'n': len(ms), 'median_ms': round(statistics.median(ms), 1), 'p95_ms': round(ms[max(0, int(len(ms) * 0.95) - 1)], 1),
            'min_ms': round(ms[0], 1), 'max_ms': round(ms[-1], 1)}


def timed(fn):
    t = time.perf_counter()
    r = fn()
    return (time.perf_counter() - t) * 1000, r


def main(base):
    email, pw = f'perf{int(time.time())}@test.com', 'Test@1234'
    requests.post(f'{base}/api/auth/register', json={'full_name': 'Perf Tester', 'email': email, 'password': pw, 'confirm_password': pw}, timeout=30)
    user = {'Authorization': 'Bearer ' + requests.post(f'{base}/api/auth/login', json={'email': email, 'password': pw}).json()['data']['token']}
    admin = {'Authorization': 'Bearer ' + requests.post(f'{base}/api/auth/login', json={'email': 'admin@ecovision.ai', 'password': os.environ.get('ADMIN_PASSWORD', 'admin1234')}).json()['data']['token']}
    out = {'measured_at': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'base': base, 'api': {}, 'notes': []}
    for name, url, h in [('GET /api/insights/dashboard', '/api/insights/dashboard', user), ('GET /api/history/', '/api/history/', user),
                         ('GET /api/recycling/guides', '/api/recycling/guides', user), ('GET /api/admin/overview', '/api/admin/overview', admin),
                         ('GET /api/admin/analytics', '/api/admin/analytics', admin)]:
        times = []
        for _ in range(20):
            ms, r = timed(lambda: requests.get(base + url, headers=h, timeout=60))
            if r.status_code == 200:
                times.append(ms)
        out['api'][name] = stats(times) if times else {'error': f'HTTP {r.status_code}'}
    images = sorted(os.listdir(SAMPLE))[:11]
    infer = []
    for i, f in enumerate(images):
        with open(os.path.join(SAMPLE, f), 'rb') as fh:
            ms, r = timed(lambda: requests.post(f'{base}/api/predict/image', headers=user, files={'image': (f, fh, 'image/jpeg')}, timeout=120))
        if r.status_code == 201 and i > 0:  # first call includes one-off model loading, reported separately
            infer.append(ms)
        elif i == 0:
            out['first_prediction_ms_including_model_load_if_cold'] = round(ms, 1)
    out['inference_end_to_end'] = stats(infer)
    out['notes'].append('Inference = upload + validation + 3-view TTA CNN + OOD check + DB insert, sequential, CPU only.')

    def user_session(_):
        return [timed(lambda: requests.get(f'{base}/api/insights/dashboard', headers=user, timeout=60))[0] for _ in range(10)]
    for workers in (5, 10):
        t0 = time.perf_counter()
        with ThreadPoolExecutor(workers) as ex:
            all_ms = [m for chunk in ex.map(user_session, range(workers)) for m in chunk]
        wall = time.perf_counter() - t0
        out[f'concurrent_{workers}_clients_dashboard'] = {**stats(all_ms), 'requests': len(all_ms), 'throughput_rps': round(len(all_ms) / wall, 1)}
    out['notes'].append('Dev server (Flask threaded, SQLite). Production would use gunicorn + MySQL; numbers are indicative, not a load test.')
    uid = requests.get(f'{base}/api/admin/users-manage', headers=admin, params={'q': email}).json()['data']['items'][0]['id']
    out['cleanup_status'] = requests.delete(f'{base}/api/admin/users/{uid}', headers=admin).status_code
    os.makedirs(os.path.join(ROOT, 'docs', 'test-results'), exist_ok=True)
    with open(os.path.join(ROOT, 'docs', 'test-results', 'performance.json'), 'w') as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='http://localhost:5000')
    main(ap.parse_args().base)
