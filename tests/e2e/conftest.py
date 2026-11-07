"""Playwright end-to-end fixtures. Run (with backend on :5000 and Vite running):
    E2E_BASE=http://localhost:5173 python3 -m pytest tests/e2e -q
Every test fails on uncaught page errors or any 5xx API response."""
import os
import time
import cv2
import numpy as np
import pytest
import requests
from playwright.sync_api import sync_playwright

BASE = os.environ.get('E2E_BASE', 'http://localhost:5173')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SAMPLE_DIR = os.path.join(ROOT, 'ml', 'datasets', 'merged')
ADMIN = ('admin@ecovision.ai', os.environ.get('E2E_ADMIN_PASSWORD', 'admin1234'))


def sample_image(category, index=5):
    folder = os.path.join(SAMPLE_DIR, category)
    return os.path.join(folder, sorted(os.listdir(folder))[index])


def _camera_video(path, out):
    """Chromium's fake webcam plays a .y4m file; build one from a real waste photo."""
    # Like a real user: the item is held inside the on-screen guide box (centre 75% of the square view).
    canvas = np.full((480, 640, 3), 200, np.uint8)
    side = int(480 * 0.75)
    canvas[(480 - side) // 2:(480 + side) // 2, (640 - side) // 2:(640 + side) // 2] = cv2.resize(cv2.imread(path), (side, side))
    frame = cv2.cvtColor(canvas, cv2.COLOR_BGR2YUV_I420).tobytes()
    with open(out, 'wb') as f:
        f.write(b'YUV4MPEG2 W640 H480 F15:1 Ip A1:1 C420jpeg\n')
        for _ in range(30):
            f.write(b'FRAME\n' + frame)
    return out


@pytest.fixture(scope='session')
def browser(tmp_path_factory):
    video = _camera_video(sample_image('battery', 5), str(tmp_path_factory.mktemp('cam') / 'battery.y4m'))
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
                                    f'--use-file-for-fake-video-capture={video}'])
        yield b
        b.close()


def new_user():
    email = f'e2e{int(time.time() * 1000)}@test.com'
    r = requests.post(f'{BASE}/api/auth/register', json={'full_name': 'Priya Kulkarni', 'email': email, 'phone': '9876543210',
                      'city': 'Pune', 'password': 'Test@1234', 'confirm_password': 'Test@1234'}, timeout=30,
                      headers={'X-Forwarded-For': f'198.51.100.{int(time.time() * 1000) % 250 + 1}'})  # test clients: spread the per-IP signup limit
    assert r.status_code == 201, r.text
    return email, 'Test@1234'


class Watch:
    def __init__(self, page):
        self.errors = []
        page.on('pageerror', lambda e: self.errors.append(f'page error: {e}'))
        page.on('response', lambda r: r.status >= 500 and '/api/' in r.url and self.errors.append(f'{r.status} {r.url}'))


@pytest.fixture
def page_factory(browser):
    contexts, watches = [], []

    def make(user=None, mobile=False, geo=None):
        opts = {'accept_downloads': True, 'permissions': ['camera', 'geolocation', 'notifications']}
        if geo:
            opts['geolocation'] = geo
        if mobile:
            opts.update(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=3)
        ctx = browser.new_context(**opts)
        ctx.set_default_timeout(20000)
        ip = f'198.18.{len(contexts) % 250}.{int(time.time() * 1000) % 250 + 1}'  # one "client" per context for per-IP rate limits
        ctx.route('**/api/**', lambda route: route.continue_(headers={**route.request.headers, 'x-forwarded-for': ip}))  # own API only (CORS)
        contexts.append(ctx)
        page = ctx.new_page()
        watches.append(Watch(page))
        if user:
            login(page, *user)
        return page

    yield make
    for c in contexts:
        c.close()
    errors = [e for w in watches for e in w.errors]
    assert not errors, '\n'.join(errors)


def login(page, email, password):
    admin = email == ADMIN[0]  # one sign-in page; the server's role decides the dashboard
    page.goto(f'{BASE}/login')
    page.fill('input[type=email]', email)
    page.fill('input[type=password]', password)
    page.click('button[type=submit]')
    page.wait_for_url('**/admin/dashboard' if admin else '**/dashboard', timeout=30000)


def go(page, path, text):
    page.goto(f'{BASE}{path}')
    page.locator('main').get_by_text(text, exact=False).first.wait_for()
    assert 'Coming soon' not in page.content()


@pytest.fixture(scope='session', autouse=True)
def cleanup_test_accounts():
    """Delete every account the E2E run created so the real database stays clean."""
    yield
    xff = {'X-Forwarded-For': '198.19.0.1'}  # its own "client" so the login rate limit can't block cleanup
    r = requests.post(f'{BASE}/api/auth/login', json={'email': ADMIN[0], 'password': ADMIN[1]}, headers=xff, timeout=30)
    assert r.status_code == 200, f'E2E cleanup could not log in as admin: {r.status_code} {r.text[:200]}'
    h = {'Authorization': f"Bearer {r.json()['data']['token']}", **xff}
    for prefix in ('e2e', 'ui', 'perf', 'crawl'):
        for _ in range(50):  # page 1 again after each round of deletions until nothing matches
            users = [u for u in requests.get(f'{BASE}/api/admin/users?search={prefix}', headers=h, timeout=30).json()['data']['items']
                     if u['email'].startswith(prefix) and u['email'].endswith('@test.com')]
            if not users:
                break
            for u in users:
                requests.delete(f"{BASE}/api/admin/users/{u['id']}", headers=h, timeout=30)
