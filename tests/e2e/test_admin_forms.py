"""Admin forms not covered elsewhere: add/edit/delete centre, add/delete quiz question, city broadcast, model page, centre detail page."""
import re
import time
from conftest import ADMIN, go, new_user


def test_admin_add_centre_then_user_opens_detail_then_delete(page_factory):
    name = f'E2E Centre {int(time.time())}'
    admin = page_factory(ADMIN)
    go(admin, '/admin/centres', 'awaiting review')
    admin.get_by_role('button', name='Add Centre').click()
    dlg = admin.get_by_role('dialog', name='Add centre')
    for lbl, v in [('Centre Name', name), ('Address', 'Station Road'), ('City', 'Mumbai'), ('Latitude', '19.0760'), ('Longitude', '72.8777'), ('Materials (comma-separated)', 'paper, plastic')]:
        dlg.get_by_label(lbl).fill(v)
    dlg.get_by_role('button', name='Save Centre').click()
    dlg.wait_for(state='detached')
    admin.keyboard.press('Escape')
    admin.get_by_role('button', name=re.compile('^verified$', re.I)).click()
    row = admin.locator('div.card', has_text=name)
    row.wait_for()
    user = page_factory(new_user())
    import requests
    from conftest import BASE
    tok = requests.post(f'{BASE}/api/auth/login', json={'email': ADMIN[0], 'password': ADMIN[1]}).json()['data']['token']
    centres = requests.get(f'{BASE}/api/centres/', headers={'Authorization': f'Bearer {tok}'}, params={'city': 'Mumbai'}).json()['data']
    items = centres['items'] if isinstance(centres, dict) else centres
    cid = next(c['id'] for c in items if c['name'] == name)
    go(user, f'/dashboard/centres/{cid}', name)
    user.get_by_text('Station Road').first.wait_for()
    admin.once('dialog', lambda d: d.accept())
    row.get_by_role('button', name='Delete').click()
    admin.get_by_text('Centre deleted.').wait_for()


def test_admin_quiz_add_and_delete(page_factory):
    q = f'E2E question {int(time.time())}?'
    page = page_factory(ADMIN)
    go(page, '/admin/quiz', 'Users get the first 10 questions')
    page.get_by_role('button', name='Add question').click()
    dlg = page.get_by_role('dialog')
    dlg.get_by_label('Question').fill(q)
    dlg.get_by_placeholder('Option 1').fill('Yes')
    dlg.get_by_placeholder('Option 2').fill('No')
    dlg.get_by_label('Explanation').fill('Because.')
    dlg.get_by_role('button', name='Save').click()
    page.get_by_text(q).wait_for()
    page.once('dialog', lambda d: d.accept())
    page.locator('div.rounded-xl', has_text=q).get_by_role('button', name='Delete').click()
    page.get_by_text(q).wait_for(state='detached')


def test_admin_city_broadcast_reaches_user(page_factory):
    user = new_user()  # registered with city Pune
    admin = page_factory(ADMIN)
    go(admin, '/admin/broadcast', 'Delivery channels')
    title = f'E2E city notice {int(time.time())}'
    admin.fill('input[placeholder^="e.g. New recycling centre"]', title)
    admin.get_by_text('One city').click()
    admin.fill('input[placeholder="City name"]', 'Pune')
    admin.get_by_text(re.compile(r'[1-9]\d* recipients?')).wait_for()
    admin.once('dialog', lambda d: d.accept())
    admin.get_by_role('button', name=re.compile('^Send$')).click()
    admin.get_by_text(re.compile('sent|delivered', re.I)).first.wait_for()
    page = page_factory(user)
    go(page, '/dashboard/notifications', title)


def test_admin_model_page_lists_versions(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin/model', 'How the AI decides')
    page.get_by_text('3.0.0').first.wait_for()
    page.get_by_text(re.compile('Active')).first.wait_for()
