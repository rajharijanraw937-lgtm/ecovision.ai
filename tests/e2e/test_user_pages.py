"""History, impact, analytics, education/quiz, rewards, notifications, profile — click every control."""
import re
import requests
from conftest import BASE, go, new_user, sample_image


def _analyze(user, category, idx=5):
    tok = requests.post(f'{BASE}/api/auth/login', json={'email': user[0], 'password': user[1]}).json()['data']['token']
    with open(sample_image(category, idx), 'rb') as f:
        r = requests.post(f'{BASE}/api/predict/image', headers={'Authorization': f'Bearer {tok}'}, files={'image': ('w.jpg', f, 'image/jpeg')}, timeout=60)
    assert r.status_code == 201, r.text


def test_dashboard_quick_actions(page_factory):
    page = page_factory(new_user())
    for label, path in [('Live Camera', 'camera'), ('Recycling Guide', 'recycling'), ('Find Centres', 'centres'), ('Analyze Waste', 'detect')]:
        go(page, '/dashboard', 'Recyclable vs non-recyclable')
        page.locator('main button', has_text=label).first.click()
        page.wait_for_url(f'**/dashboard/{path}')


def test_history_filters_detail_weight_exports_delete(page_factory):
    user = new_user()
    _analyze(user, 'glass'); _analyze(user, 'metal', 9)
    page = page_factory(user)
    go(page, '/dashboard/history', '2 records')
    page.locator('select').first.select_option('glass')
    page.get_by_text('1 record').wait_for()
    page.locator('select').first.select_option('')
    page.locator('select').nth(1).select_option('confidence')
    for kind in ('CSV', 'PDF'):
        with page.expect_download() as d:
            page.get_by_role('button', name=kind).click()
        assert d.value.suggested_filename.endswith(kind.lower())
    page.locator('a[href^="/dashboard/history/"]').first.click()
    page.get_by_text('Disposal:').wait_for()
    page.wait_for_selector('img[alt="Analyzed waste"]')
    page.fill('input[type=number]', '0.4')
    page.get_by_role('button', name='Save').click()
    page.get_by_text('Weight saved').wait_for()
    page.once('dialog', lambda d: d.accept())
    page.get_by_role('button', name='Delete').click()
    page.wait_for_url('**/dashboard/history')
    page.get_by_text('1 record').wait_for()
    page.once('dialog', lambda d: d.accept())
    page.get_by_role('button', name='Clear all').click()
    page.get_by_text('No records match').wait_for()


def test_impact_log_goal_delete_and_analytics(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/environmental', 'My Impact')
    page.locator('select').first.select_option('metal')
    page.fill('input[placeholder="kg"]', '2')
    page.get_by_role('button', name='Add').click()
    page.get_by_text('Weight logged').wait_for()
    page.get_by_text('9.722 kg').first.wait_for()
    page.fill('input[placeholder="Goal (kg / month)"]', '10')
    page.get_by_role('button', name='Save').click()
    page.get_by_text('2 kg of 10 kg this month').wait_for()
    page.once('dialog', lambda d: d.accept())
    page.get_by_role('button', name='Delete record').click()
    page.get_by_text('0 kg of 10 kg this month').wait_for()
    go(page, '/dashboard/analytics', 'Waste category distribution')
    for preset in ('Today', '7 days', '90 days', '30 days'):
        page.get_by_role('button', name=preset).click()
        page.get_by_text('Daily analyses').wait_for()
    with page.expect_download():
        page.get_by_role('button', name='CSV').click()


def test_education_tabs_and_quiz(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/education', 'Guides & Tutorials')
    page.get_by_text('Home composting').click()
    page.get_by_text('Choose a container').wait_for()
    page.get_by_role('button', name='Articles').click(); page.get_by_text('The 3 Rs').wait_for()
    page.get_by_role('button', name='Faq').click(); page.get_by_text('Can I recycle pizza boxes?').click()
    page.get_by_role('button', name='Recycling Quiz').click()
    page.get_by_text('Submit answers').wait_for()
    for card in page.locator('.lg\\:col-span-2 > .card').all():
        card.locator('button').first.click()
    page.get_by_role('button', name=re.compile('Submit answers')).click()
    page.get_by_text('% correct').wait_for()
    page.get_by_text('Your quiz history').wait_for()
    page.get_by_role('button', name='Try again').click()


def test_rewards_notifications_profile(page_factory, tmp_path):
    user = new_user()
    _analyze(user, 'plastic', 7)
    page = page_factory(user)
    go(page, '/dashboard/rewards', 'How points work')
    page.get_by_text('First Detection').first.wait_for()
    page.get_by_label('Show me on the leaderboard').click()
    page.get_by_text('Priya K.').first.wait_for()
    go(page, '/dashboard/notifications', 'Where to notify me')
    page.get_by_text('New badge: First Detection').wait_for()
    page.get_by_role('button', name='Mark all read').click()
    page.get_by_text('0 unread').wait_for()
    # Headless Chromium has no push service; the toggle must still give clear feedback instead of failing silently.
    page.get_by_label('Browser notifications').click()
    page.get_by_text(re.compile('Browser notifications turned on|push service not available|not granted|permission denied')).wait_for(timeout=30000)
    go(page, '/dashboard/profile', 'My Profile & Settings')
    page.set_input_files('input[type=file]', sample_image('textile'))
    page.get_by_text('Profile picture updated').wait_for()
    page.wait_for_selector('img[alt="Profile"]')
    page.locator('input').nth(1).fill('Priya K Kulkarni')
    page.get_by_role('button', name='Save Profile').click()
    page.get_by_text('Profile updated successfully').wait_for()
    pw = page.locator('input[type=password]')
    pw.nth(0).fill(user[1]); pw.nth(1).fill('New@12345'); pw.nth(2).fill('New@12345')
    page.get_by_role('button', name='Change Password').click()
    page.get_by_text('Password changed successfully').wait_for()
