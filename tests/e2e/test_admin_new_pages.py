"""Analytics & Reports, System Health, Settings and the corrections approve/reject workflow, end to end."""
import re
from conftest import ADMIN, go, new_user, sample_image


def test_analytics_range_and_exports(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin/analytics', 'Platform activity, environmental impact')
    page.get_by_role('button', name=re.compile('^90d$|90 days', re.I)).first.click()
    page.get_by_text(re.compile('Predictions', re.I)).first.wait_for()
    for label in ('Export predictions CSV', 'Export analytics CSV'):
        with page.expect_download() as dl:
            page.get_by_role('button', name=label).click()
        assert open(dl.value.path()).readline().split(',')[0] in ('id', 'period')


def test_health_deep_check(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin/health', 'Live status of the AI pipeline')
    page.get_by_text('Database').first.wait_for()
    page.get_by_role('button', name=re.compile('deep check', re.I)).click()
    page.get_by_text(re.compile('Inference test', re.I)).first.wait_for(timeout=120000)


def test_settings_override_and_reset(page_factory):
    page = page_factory(ADMIN)
    go(page, '/admin/settings', 'Runtime configuration')
    page.get_by_label(re.compile('^AI confidence threshold')).fill('0.8')
    page.get_by_role('button', name='Save thresholds').click()
    page.get_by_text('Thresholds saved.').wait_for()
    page.get_by_text('admin override').first.wait_for()
    page.get_by_role('button', name='Reset to calibrated').click()
    page.get_by_text('Reset to calibrated thresholds.').wait_for()
    page.get_by_text('calibrated', exact=True).first.wait_for()


def test_user_correction_then_admin_rejects_with_note(page_factory):
    user = page_factory(new_user())
    go(user, '/dashboard/detect', 'Analyze Waste')
    user.set_input_files('input[type=file]', sample_image('plastic', 11))
    user.get_by_role('button', name='Analyze Waste').click()
    user.get_by_text(re.compile('Detection Complete|Low Confidence Result')).wait_for(timeout=60000)
    if user.get_by_role('button', name='Wrong result? Tell us what it is').count():
        user.get_by_role('button', name='Wrong result? Tell us what it is').click()
    user.get_by_role('button', name='glass', exact=True).click()
    user.get_by_role('button', name=re.compile('^Save')).click()
    user.get_by_text('Thanks — saved as').wait_for()
    admin = page_factory(ADMIN)
    go(admin, '/admin/feedback', 'Where users say the AI was wrong')
    admin.get_by_role('button', name='Reject', exact=True).first.click()  # newest correction first = the one just submitted
    dlg = admin.get_by_role('dialog')
    dlg.locator('textarea, input').first.fill('Photo shows a PET bottle, not glass.')
    dlg.get_by_role('button', name=re.compile('Reject')).click()
    admin.get_by_text('Correction rejected').wait_for()  # saved before switching tabs (else the list loads stale)
    admin.get_by_role('button', name='rejected', exact=True).click()
    admin.get_by_text('Photo shows a PET bottle, not glass.').first.wait_for()
    go(user, '/dashboard/notifications', 'Where to notify me')
    user.get_by_text(re.compile('correction', re.I)).first.wait_for()
