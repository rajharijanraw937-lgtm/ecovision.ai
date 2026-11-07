"""Sign-in pages have a Back button: returns to the previous page, or home when opened directly."""
from conftest import BASE


def test_back_from_sign_in_pages(page_factory):
    page = page_factory()
    page.goto(f'{BASE}/')
    page.get_by_role('link', name='Sign In').first.click(); page.wait_for_url('**/login')
    page.get_by_role('link', name='Create an account').click(); page.wait_for_url('**/register')
    page.get_by_role('button', name='Back').click(); page.wait_for_url('**/login')
    page.get_by_role('link', name='Forgot Password?').click(); page.wait_for_url('**/forgot-password')
    page.get_by_role('button', name='Back').click(); page.wait_for_url('**/login')
    page.get_by_role('button', name='Back').click(); page.wait_for_url(f'{BASE}/')  # back to where Sign In was clicked
    # opened directly in a new tab → Back goes home
    fresh = page.context.new_page(); fresh.goto(f'{BASE}/login')
    fresh.get_by_role('button', name='Back').click(); fresh.wait_for_url(f'{BASE}/')
