"""Map (geolocation, filters, suggest a place), community, admin panel and landing page."""
import re
import time
from conftest import ADMIN, BASE, go, new_user

MUMBAI = {'latitude': 19.0760, 'longitude': 72.8777}


def test_landing_page_links(page_factory):
    page = page_factory()
    page.goto(BASE)
    for anchor in ('How it Works', 'Features', 'Impact', 'Contact'):
        page.get_by_role('link', name=anchor).first.click()
    page.get_by_role('link', name='Get Started').first.click()
    page.wait_for_url('**/register')
    page.goto(BASE); page.get_by_role('link', name='Sign In').first.click(); page.wait_for_url('**/login')


def test_map_location_filters_and_suggest_place_then_admin_verifies(page_factory):
    page = page_factory(new_user(), geo=MUMBAI)
    go(page, '/dashboard/centres', 'Find Recycling Shops Near You')
    page.get_by_role('button', name='Use my location').click()
    status = page.get_by_text(re.compile(r'\d+ places? within 5 km of your location')).first
    status.wait_for(timeout=150000)
    if int(status.inner_text().split()[0]) > 0:
        page.wait_for_selector('.leaflet-marker-icon', timeout=30000)
        page.locator('.space-y-3 .card').first.click()  # list item -> selects marker
    else:  # public Overpass server busy: the page must explain it, not fail silently
        page.get_by_text(re.compile('did not respond|No recycling facilities found')).wait_for()
    page.get_by_role('button', name='E-waste centres').click()
    page.get_by_text(re.compile(r'within 5 km of your location')).wait_for(timeout=150000)
    page.get_by_role('button', name='Suggest a place').click()
    page.fill('input[placeholder="Name of shop / centre *"]', 'Sai Kabadi Bhandar E2E')
    page.get_by_role('button', name='Pick on map').click()
    page.locator('.leaflet-container').click(position={'x': 60, 'y': 360})  # away from the open popup
    page.get_by_text('Location set:').wait_for()
    page.locator('div.card', has_text='Suggest a missing place').get_by_role('button', name='Paper', exact=True).click()
    page.get_by_role('button', name='Submit suggestion').click()
    page.get_by_text('will appear on the map after an admin verifies it').wait_for()
    page.get_by_text('pending review').wait_for()

    admin = page_factory(ADMIN)
    go(admin, '/admin/centres', 'awaiting review')
    row = admin.locator('div.card', has_text='Sai Kabadi Bhandar E2E')
    row.get_by_role('button', name='Verify').click()
    admin.get_by_text('"Sai Kabadi Bhandar E2E" is now public.').wait_for()
    admin.get_by_role('button', name=re.compile('^verified$', re.I)).click()
    row = admin.locator('div.card', has_text='Sai Kabadi Bhandar E2E')
    admin.once('dialog', lambda d: d.accept())
    row.get_by_role('button', name='Delete').click()
    admin.get_by_text('Centre deleted.').wait_for()


def test_community_feed_comments_events_challenges_and_moderation(page_factory):
    CH = f'Paper week E2E {int(time.time())}'  # unique per run: a failed earlier run can't leave a clashing duplicate
    author, reader = new_user(), new_user()
    page = page_factory(author)
    go(page, '/dashboard/community', 'Share with the community')
    page.fill('input[placeholder="Title"]', 'Segregate wet and dry E2E')
    page.fill('textarea', 'Two bins in the kitchen make it easy.')
    page.get_by_role('button', name='Post').click()
    page.get_by_text('Posted!').wait_for()
    page.get_by_role('button', name='Cleanup Events').click()
    page.fill('input[placeholder="Event title"]', 'Beach cleanup E2E')
    page.fill('input[placeholder="City"]', 'Pune')
    page.locator('input[type=datetime-local]').nth(0).fill('2027-03-01T09:00')
    page.locator('input[type=datetime-local]').nth(1).fill('2027-03-01T12:00')
    page.get_by_role('button', name='Create event').click()
    page.get_by_text('Event created').wait_for()
    page.get_by_role('button', name='Community Stats').click()
    page.get_by_text('Community detections by category').wait_for()

    other = page_factory(reader)
    go(other, '/dashboard/community', 'Segregate wet and dry E2E')
    post = other.locator('div.card', has_text='Segregate wet and dry E2E')
    post.locator('button').first.click()  # like
    post.locator('button').nth(1).click()  # open comments
    post.locator('input[placeholder="Write a comment..."]').fill('Great tip!')
    post.get_by_role('button', name='Post').click()
    post.get_by_text('Great tip!').wait_for()
    post.get_by_role('button', name='Report').first.click()
    post.get_by_role('button', name='Submit').click()
    post.get_by_text('Reported. Thank you.').wait_for()
    other.get_by_role('button', name='Cleanup Events').click()
    other.locator('div.card', has_text='Beach cleanup E2E').get_by_role('button', name="I'll join").click()
    other.get_by_role('button', name='Cancel my RSVP').wait_for()

    admin = page_factory(ADMIN)
    go(admin, '/admin/moderation', 'Community Moderation')
    admin.locator('div.card', has_text='Segregate wet and dry E2E').get_by_role('button', name='Resolve').click()
    admin.get_by_text('Reports resolved.').wait_for()
    admin.fill('input[placeholder^="Title (e.g."]', CH)
    admin.locator('input[type=datetime-local]').nth(0).fill('2026-01-01T00:00')
    admin.locator('input[type=datetime-local]').nth(1).fill('2027-12-31T00:00')
    admin.get_by_role('button', name='Create challenge').click()
    admin.get_by_text('Challenge created').wait_for()
    other.get_by_role('button', name='Challenges').click()
    other.locator('div.card', has_text=CH).get_by_role('button', name='Join challenge').click()
    other.locator('div.card', has_text=CH).get_by_role('button', name='Leave').wait_for()
    admin.reload()
    admin.once('dialog', lambda d: d.accept())
    admin.locator('li', has_text=CH).get_by_role('button', name='Delete').click()
    admin.get_by_text('Challenge deleted').wait_for()


def test_admin_pages(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin', 'Platform management, AI monitoring')
    go(page, '/admin/users', 'registered user')
    page.fill('input[placeholder="Search name, email, city or phone"]', 'admin@')
    page.get_by_text('admin@ecovision.ai').first.wait_for()
    go(page, '/admin/predictions', 'Clear filters')
    go(page, '/admin/logs', 'entries')
    assert page.get_by_role('button', name=re.compile('Switch to user', re.I)).count() == 0
