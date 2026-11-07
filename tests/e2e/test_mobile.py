"""Phone-sized viewport (390x844, touch): menu works, no page scrolls sideways, key flows usable."""
from conftest import BASE, go, new_user, sample_image

PAGES = [
    ('/dashboard', 'Recyclable vs non-recyclable'), ('/dashboard/detect', 'Analyze Waste'), ('/dashboard/camera', 'Live Camera Detection'),
    ('/dashboard/recycling', 'Recycling Guide'), ('/dashboard/centres', 'Find Recycling Shops'), ('/dashboard/history', 'Prediction History'),
    ('/dashboard/environmental', 'My Impact'), ('/dashboard/analytics', 'Analytics'), ('/dashboard/education', 'Waste Education'),
    ('/dashboard/mistakes', 'Common Recycling Mistakes'), ('/dashboard/rewards', 'Rewards'), ('/dashboard/community', 'Community'),
    ('/dashboard/notifications', 'Notifications'), ('/dashboard/profile', 'My Profile & Settings'),
]


def _no_horizontal_scroll(page, path):
    overflow = page.evaluate('''() => Math.max(document.documentElement.scrollWidth - window.innerWidth,
        ...[...document.querySelectorAll('main')].map(e => e.scrollWidth - e.clientWidth))''')
    # intentional sideways scrollers (tab strips, wide tables with overflow-x-auto) are allowed; the page itself must not be
    assert overflow <= 1, f'{path} scrolls sideways by {overflow}px on a phone'


def test_every_page_fits_a_phone_screen(page_factory):
    page = page_factory(new_user(), mobile=True)
    for path, text in PAGES:
        go(page, path, text)
        page.wait_for_timeout(300)
        _no_horizontal_scroll(page, path)


def test_mobile_menu_navigation_and_detection(page_factory):
    page = page_factory(new_user(), mobile=True)
    go(page, '/dashboard', 'Recyclable vs non-recyclable')
    sidebar = page.locator('aside')
    assert sidebar.bounding_box()['x'] < 0, 'sidebar should start hidden on phones'
    page.get_by_role('button', name='Open menu').tap()
    page.wait_for_function("() => document.querySelector('aside').getBoundingClientRect().x >= 0")
    page.locator('aside').get_by_role('link', name='AI Waste Detection').tap()
    page.wait_for_url('**/dashboard/detect')
    page.wait_for_function("() => document.querySelector('aside').getBoundingClientRect().right <= 0")  # closes after navigating
    page.set_input_files('input[type=file]', sample_image('plastic', 7))
    page.get_by_role('button', name='Analyze Waste').tap()
    page.get_by_text('Detection Complete').wait_for(timeout=60000)
    _no_horizontal_scroll(page, '/dashboard/detect (result)')
    page.get_by_role('button', name='Notifications (').tap()
    page.wait_for_url('**/dashboard/notifications')


def test_landing_and_login_on_phone(page_factory):
    page = page_factory(mobile=True)
    page.goto(BASE)
    _no_horizontal_scroll(page, '/')
    page.goto(f'{BASE}/login')
    _no_horizontal_scroll(page, '/login')
