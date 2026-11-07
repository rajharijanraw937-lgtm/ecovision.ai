"""Notifications page: Send me a test (in-app result), mark all read, delete."""
import re
from conftest import go, new_user


def test_notification_buttons(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/notifications', 'Where to notify me')
    page.get_by_role('button', name='Send me a test').click()
    page.get_by_role('list', name='Test results').get_by_text('Delivered').first.wait_for()
    page.get_by_role('button', name=re.compile('Test notification')).first.wait_for()
    page.get_by_role('button', name='Mark all read').click()
    page.get_by_text(re.compile('^0 unread')).wait_for()
    n = page.get_by_role('button', name='Delete').count()
    page.once('dialog', lambda d: d.accept())
    page.get_by_role('button', name='Delete').first.click()
    page.wait_for_function(f"document.querySelectorAll('[aria-label=Delete]').length < {n}")
