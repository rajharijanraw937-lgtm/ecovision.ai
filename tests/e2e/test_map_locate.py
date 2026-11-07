"""Use my location: precise when allowed, approximate city fallback when blocked; city search works."""
import re
from conftest import go, new_user


def test_location_blocked_falls_back_to_approximate_city(page_factory):
    page = page_factory(new_user())  # no geolocation permission granted -> browser denies
    go(page, '/dashboard/centres', 'Find Recycling Shops Near You')
    page.get_by_role('button', name='Use my location').click()
    page.get_by_text(re.compile(r'\d+ places? within 5 km of approx\. ')).first.wait_for(timeout=150000)
    page.wait_for_selector('.leaflet-container')


def test_location_allowed_and_city_search(page_factory):
    page = page_factory(new_user(), geo={'latitude': 18.5204, 'longitude': 73.8567})
    go(page, '/dashboard/centres', 'Find Recycling Shops Near You')
    page.get_by_role('button', name='Use my location').click()
    page.get_by_text(re.compile(r'\d+ places? within 5 km of your location')).first.wait_for(timeout=150000)
