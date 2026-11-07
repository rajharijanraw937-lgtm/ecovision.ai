"""Auth, upload detection, live camera (fake webcam fed a real battery photo), recycling guide, mistakes."""
import re
from conftest import BASE, go, new_user, sample_image


def test_register_login_logout_ui(page_factory):
    page = page_factory()
    page.goto(f'{BASE}/register')
    email = f"ui{__import__('time').time_ns()}@test.com"
    for placeholder, value in [('Jane Smith', 'Asha Verma'), ('jane@example.com', email), ('+61 400 000 000', '9876543210'), ('Sydney', 'Pune')]:
        page.fill(f'input[placeholder="{placeholder}"]', value)
    pw = page.locator('input[type=password]')
    pw.nth(0).fill('Test@1234'); pw.nth(1).fill('Test@1234')
    page.click('button[type=submit]')
    page.wait_for_url('**/dashboard')
    page.get_by_text('Welcome back, Asha').wait_for()
    page.get_by_role('button', name='Logout').click()
    page.wait_for_url('**/login')  # user logout returns to the user login page
    page.goto(f'{BASE}/login')
    page.fill('input[type=email]', email); page.fill('input[type=password]', 'wrong-pass')
    page.click('button[type=submit]')
    page.get_by_text('Invalid email or password').wait_for()


def test_upload_detection_reward_guide_and_centres(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/detect', 'Analyze Waste')
    page.set_input_files('input[type=file]', sample_image('cardboard'))
    page.get_by_role('button', name='Analyze Waste').click()
    page.get_by_text('Detection Complete').wait_for(timeout=60000)
    assert page.get_by_text('CARDBOARD').first.is_visible()
    page.get_by_text('+10 points').wait_for()
    page.get_by_text('How to clean, prepare & recycle').wait_for()
    page.get_by_role('button', name='Find Recycling Centres').click()
    page.wait_for_url(re.compile(r'.*/dashboard/centres\?material=cardboard'))
    page.get_by_text('Showing facilities for: Cardboard').wait_for()


def test_invalid_upload_is_rejected(page_factory, tmp_path):
    page = page_factory(new_user())
    bad = tmp_path / 'notes.txt'; bad.write_text('hello')
    go(page, '/dashboard/detect', 'Analyze Waste')
    page.set_input_files('input[type=file]', str(bad))
    page.get_by_text('Unsupported format').wait_for()
    assert page.get_by_role('button', name='Analyze Waste').is_disabled()


def test_live_camera_classifies_real_frame(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/camera', 'Live Camera Detection')
    page.get_by_role('button', name='Start Camera').click()
    page.wait_for_function("() => { const v = document.querySelector('video'); return v && v.videoWidth > 0 }")
    page.get_by_role('button', name='Capture & Analyze').click()
    page.get_by_text('Last Result').wait_for(timeout=60000)
    assert 'battery' in page.locator('text=Last Result >> xpath=..').inner_text().lower()
    page.get_by_role('button', name='Find Recycling Centres').wait_for()
    page.get_by_role('button', name='Stop Camera').click()
    page.get_by_text('Camera not active').wait_for()
    assert page.evaluate("() => !document.querySelector('video').srcObject")


def test_recycling_guide_search_region_and_categories(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/recycling', 'Recycling Guide')
    page.fill('input[placeholder^="Search an item"]', 'old phone')
    page.locator('div.absolute.z-20 button').first.click()
    page.get_by_text('Local rules — India').wait_for()
    page.select_option('select', 'AU')
    page.get_by_text('Local rules — Australia').wait_for()
    for name in ['Plastic', 'Battery', 'Electronic Waste', 'General Waste', 'Textile', 'Organic']:
        page.locator('button.card', has_text=name).first.click()
        page.get_by_text('How to clean, prepare & recycle').wait_for()


def test_common_mistakes_search_and_link(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/mistakes', 'Common Recycling Mistakes')
    page.fill('input[placeholder^="Search mistakes"]', 'battery')
    assert page.locator('div.card').count() == 1
    page.get_by_role('button', name='Full recycling guide').click()
    page.wait_for_url(re.compile(r'.*category=battery'))
