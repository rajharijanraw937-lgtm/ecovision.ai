"""Map opens on Mumbai; Suggest a place works by typed address (India geocoding) or by Pick on map, with no location set first."""
import re
from conftest import go, new_user


def test_suggest_by_address_and_pick_on_map(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/centres', 'Find Recycling Shops Near You')
    page.wait_for_selector('.leaflet-container')
    page.get_by_text(re.compile(r'places? within 5 km of Mumbai|Searching OpenStreetMap')).first.wait_for()
    page.get_by_role('button', name='Suggest a place').click()
    page.fill('input[placeholder="Name of shop / centre *"]', 'Vasai Scrap E2E')
    page.fill('input[placeholder="Address / landmark"]', 'Bhayandar East')
    page.fill('input[placeholder="City"]', 'Mumbai')
    page.get_by_role('button', name='Find address on map').click()
    page.get_by_text(re.compile(r'^Found: .*Bhayandar')).wait_for(timeout=30000)
    lat = float(re.search(r'Location set: ([\d.]+)', page.get_by_text('Location set:').inner_text()).group(1))
    assert 19.2 < lat < 19.4, lat  # Bhayandar East, Mumbai region - not some other country
    page.get_by_role('button', name='Pick on map').click()
    page.locator('.leaflet-container').click(position={'x': 80, 'y': 300})
    page.get_by_text('Location set. Finish the suggestion form above.').wait_for()
    page.locator('div.card', has_text='Suggest a missing place').get_by_role('button', name='Paper', exact=True).click()
    page.get_by_role('button', name='Submit suggestion').click()
    page.get_by_text('will appear on the map after an admin verifies it').wait_for()
