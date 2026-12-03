"""New slate/indigo admin console: every section loads and its main buttons work."""
import re
import time
from conftest import ADMIN, BASE, go, new_user

SECTIONS = [('Dashboard', 'Platform management, AI monitoring'), ('User Management', 'registered user'), ('AI Predictions', 'Clear filters'),
            ('AI Model Management', 'How the AI decides'), ('Waste Categories', 'Recycling categories'),
            ('Recycling Centre Management', 'awaiting review'), ('User Corrections', 'Where users say the AI was wrong'),
            ('Analytics & Reports', 'Platform activity, environmental impact'), ('System Health', 'Live status of the AI pipeline'),
            ('Settings', 'Runtime configuration')]
MOVED = [('/admin/users', 'Broadcast message', 'Delivery channels'), ('/admin/users', 'Community moderation', 'Community Moderation'),
         ('/admin/categories', 'Quiz questions', 'Users get the first 10 questions'), ('/admin/health', 'Audit logs', 'entries')]


def test_sidebar_reaches_every_section(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin', 'Platform management, AI monitoring')
    for link, marker in SECTIONS:
        page.locator('aside').get_by_role('link', name=re.compile(f'^{re.escape(link)}')).click()
        page.get_by_text(marker).first.wait_for()
    aside = page.locator('aside')
    assert aside.get_by_role('link').count() == len(SECTIONS)  # exactly the 10 admin modules (+ Logout button)
    assert aside.get_by_role('button', name='Logout').count() == 1
    assert page.get_by_text(re.compile('Switch to user|User login', re.I)).count() == 0
    for path, link, marker in MOVED:  # features moved out of the sidebar stay reachable from their parent page
        go(page, path, {'/admin/users': 'registered user', '/admin/categories': 'Recycling categories', '/admin/health': 'Live status'}[path])
        page.locator('main').get_by_role('link', name=link).click()
        page.get_by_text(marker).first.wait_for()
    page.goto(f'{BASE}/dashboard')
    page.wait_for_url('**/admin/dashboard')  # admins cannot open the user app


def test_users_search_view_edit_toggle(page_factory):
    email, _ = new_user()
    page = page_factory(ADMIN)
    go(page, '/admin/users', 'registered user')
    page.fill('input[placeholder="Search name, email, city or phone"]', email)
    row = page.locator('tr', has_text=email)
    row.wait_for()
    row.get_by_role('button', name='View').click()
    page.get_by_role('dialog', name='User profile').wait_for()
    page.get_by_role('dialog').get_by_role('button', name='Close').first.click()
    row.get_by_role('button', name='Edit').click()
    dlg = page.get_by_role('dialog', name='Edit user')
    dlg.locator('input').nth(0).fill('Raj Harijan')
    dlg.get_by_role('button', name=re.compile('^Save')).click()
    page.get_by_text(re.compile('updated|saved', re.I)).first.wait_for()
    page.locator('tr', has_text=email).get_by_text('Raj Harijan').wait_for()
    page.locator('tr', has_text=email).get_by_role('button', name='Toggle active').click()
    page.locator('tr', has_text=email).get_by_text('Inactive').wait_for()


def test_category_quiz_and_broadcast(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin/categories', 'Recycling categories')
    page.get_by_role('button', name=re.compile('Add category')).first.click()
    name = f'e2e{int(time.time())}'
    page.fill('input[placeholder="e.g. plastic"]', name)
    page.get_by_role('dialog').locator('input').nth(1).fill('E2E Ceramic')
    page.get_by_role('dialog').get_by_role('button', name=re.compile('^(Create|Add|Save)')).click()
    page.get_by_text('E2E Ceramic').first.wait_for()
    page.once('dialog', lambda d: d.accept())
    page.get_by_text(name, exact=True).first.locator('xpath=ancestor::*[.//button[@aria-label="Delete"]][1]').get_by_role('button', name='Delete').click()
    page.get_by_text(re.compile('deleted', re.I)).first.wait_for()

    go(page, '/admin/quiz', 'Users get the first 10 questions')
    assert page.get_by_role('button', name='Edit').count() >= 1

    go(page, '/admin/broadcast', 'Delivery channels')
    page.fill('input[placeholder^="e.g. New recycling centre"]', 'E2E announcement')
    page.get_by_text(re.compile(r'\d+ (users?|recipients?)')).first.wait_for()


def test_predictions_feedback_model_logs(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin/predictions', 'Clear filters')
    page.locator('select').first.select_option('uncertain')
    page.get_by_role('button', name='Clear filters').click()
    go(page, '/admin/feedback', 'Where users say the AI was wrong')
    go(page, '/admin/model', 'How the AI decides')
    page.get_by_text(re.compile('Active')).first.wait_for()
    go(page, '/admin/logs', 'entries')
    page.get_by_role('button', name=re.compile('System errors')).click()
    page.get_by_role('button', name=re.compile('Admin actions')).click()
    page.locator('tbody tr').first.click()


def test_non_admin_is_kept_out(page_factory):
    page = page_factory(new_user())
    page.goto(f'{BASE}/admin/users')
    page.wait_for_url('**/dashboard')


def test_admin_inbox_receives_signup_and_user_app_does_not(page_factory):
    email, pw = new_user()
    page = page_factory(ADMIN)
    go(page, '/admin/notifications', 'New user registered')
    page.get_by_role('button', name=re.compile('Admin notifications')).wait_for()
    page.get_by_role('button', name='Mark all read').click()
    page.get_by_text('All notifications marked read.').wait_for()
    page.get_by_text(re.compile('^0 unread')).wait_for()
    user = page_factory((email, pw))
    go(user, '/dashboard/notifications', 'Where to notify me')
    assert user.get_by_text('New user registered').count() == 0
    assert user.get_by_label('Email notifications').count() == 0 and user.get_by_label('SMS notifications').count() == 0


def test_new_dashboard_buttons(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin', 'Platform management, AI monitoring')
    with page.expect_download() as dl:
        page.get_by_role('button', name='Export Report (CSV)').click()
    path = dl.value.path()
    assert open(path).readline().startswith('id,created_at_ist,user_id')
    page.get_by_text('Report downloaded').wait_for()
    page.get_by_role('button', name='Add Recycling Centre').click()
    page.get_by_role('dialog', name='Add centre').wait_for()
    page.keyboard.press('Escape')
    page.get_by_label('Search users').fill('admin@')
    page.get_by_label('Search users').press('Enter')
    page.wait_for_url('**/admin/users?q=admin%40')
    page.locator('tr', has_text='admin@ecovision.ai').first.wait_for()
    page.get_by_role('button', name=re.compile('Admin notifications')).click()
    page.wait_for_url('**/admin/notifications')
    go(page, '/admin', 'Platform management, AI monitoring')
    page.get_by_role('link', name=re.compile('View all')).click()
    page.wait_for_url('**/admin/logs')


def test_single_login_routes_by_role(page_factory):
    email, pw = new_user()
    page = page_factory()
    page.goto(f'{BASE}/admin/login')
    page.wait_for_url('**/login')  # old admin URL now lands on the one login page
    page.get_by_role('heading', name='Sign In').wait_for()
    assert page.get_by_role('link', name=re.compile('Admin|User Login', re.I)).count() == 0  # no role choice anywhere
    assert page.locator('select').count() == 0
    page.fill('input[type=email]', email); page.fill('input[type=password]', 'Wrong-pass1')
    page.click('button[type=submit]')
    page.get_by_role('alert').get_by_text('Invalid email or password').wait_for()
    page.fill('input[type=password]', pw)
    page.click('button[type=submit]')
    page.wait_for_url('**/dashboard')
    aside = page.locator('aside')
    assert aside.get_by_role('link').count() == 10  # exactly the 10 user modules
    assert page.get_by_text(re.compile('Admin Panel|Admin Console|Admin login', re.I)).count() == 0
    for path in ('/admin/dashboard', '/admin/users', '/admin/settings'):
        page.goto(f'{BASE}{path}')
        page.wait_for_url('**/dashboard')  # signed-in user cannot open admin pages
    aside.get_by_role('button', name='Logout').click()
    page.wait_for_url('**/login')
    page.fill('input[type=email]', ADMIN[0]); page.fill('input[type=password]', ADMIN[1])
    page.click('button[type=submit]')
    page.wait_for_url('**/admin/dashboard')  # same form, admin role → admin console
    assert page.get_by_text(re.compile('Switch to user', re.I)).count() == 0
    for link, url in (('Get Started', '**/register'), ('Start Detecting Waste', '**/login')):
        page.goto(f'{BASE}/')
        page.get_by_role('link', name=link).first.click()  # old session must never open a dashboard directly
        page.wait_for_url(url)
        page.locator('input[type=email]').wait_for()
        page.goto(f'{BASE}/login'); page.fill('input[type=email]', ADMIN[0]); page.fill('input[type=password]', ADMIN[1])
        page.click('button[type=submit]'); page.wait_for_url('**/admin/dashboard')
    page.goto(f'{BASE}/')
    page.get_by_role('link', name='Sign In').first.click()  # old admin session must not reopen the admin panel
    page.wait_for_url('**/login')
    page.get_by_role('heading', name='Sign In').wait_for()
    page.goto(f'{BASE}/admin/dashboard')
    page.wait_for_url('**/login')  # that session was signed out
    page.fill('input[type=email]', ADMIN[0]); page.fill('input[type=password]', ADMIN[1])
    page.click('button[type=submit]')
    page.wait_for_url('**/admin/dashboard')
    page.locator('aside').get_by_role('button', name='Logout').click()
    page.wait_for_url('**/login')
    page.goto(f'{BASE}/dashboard/history')
    page.wait_for_url('**/login')  # protected after logout


def test_admin_logout_and_forgot_password_flow(page_factory):
    email, pw = new_user()
    page = page_factory()
    page.goto(f'{BASE}/login')
    page.get_by_role('link', name='Forgot Password').click()
    page.fill('input[type=email]', email)
    page.get_by_role('button', name='Request password reset').click()
    page.get_by_text('the administrator has been notified').wait_for()
    admin = page_factory(ADMIN)
    go(admin, '/admin/notifications', 'Password reset requested')
    go(admin, '/admin/users', 'registered user')
    admin.fill('input[placeholder="Search name, email, city or phone"]', email)
    admin.locator('tr', has_text=email).get_by_role('button', name='View').click()
    admin.once('dialog', lambda d: d.accept())
    admin.get_by_role('button', name='Issue temporary password').click()
    temp = admin.get_by_label('Temporary password').inner_text()
    page.goto(f'{BASE}/login')
    page.fill('input[type=email]', email); page.fill('input[type=password]', temp)
    page.click('button[type=submit]')
    page.wait_for_url('**/dashboard')
    admin.keyboard.press('Escape')
    admin.locator('aside').get_by_role('button', name='Logout').click()
    admin.wait_for_url('**/login')  # both roles log out to the same page
    admin.get_by_role('heading', name='Sign In').wait_for()
    admin.goto(f'{BASE}/admin/users')
    admin.wait_for_url('**/login')
