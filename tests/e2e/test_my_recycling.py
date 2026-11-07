"""Smart recommendation + I Recycled This after detection; My Recycling page: log, goals, corrections, monthly report."""
import re
from conftest import go, new_user, sample_image


def test_detection_recommendation_and_recycled_log_feed_goals_report(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/detect', 'Analyze Waste')
    page.set_input_files('input[type=file]', sample_image('cardboard'))
    page.get_by_role('button', name='Analyze Waste').click()
    page.get_by_text('Detection Complete').wait_for(timeout=60000)
    rec = page.get_by_label('Smart recycling recommendation')
    rec.get_by_text('Blue bin — dry waste').wait_for()
    rec.get_by_text('Nearby places for Cardboard').wait_for()
    rec.get_by_text('Accepted nearby:').wait_for(timeout=150000)
    rec.get_by_role('link', name=re.compile('How to recycle')).click()
    page.get_by_role('button', name='I Recycled This').click()
    form = page.get_by_role('form', name='I recycled this')
    assert form.get_by_label('Material').input_value() == 'cardboard'  # prefilled from the AI result
    form.get_by_label('Weight (kg)').fill('1.5'); form.get_by_label('Quantity (items, optional)').fill('3')
    form.get_by_label('Recycling method').select_option('scrap_dealer')
    form.get_by_role('button', name='Save recycling log').click()
    page.get_by_text('Logged 1.5 kg of cardboard as recycled.').wait_for()

    page.locator('aside').get_by_role('link', name='Smart Recommendation').click()
    page.wait_for_url('**/dashboard/smart-recommendation')
    page.get_by_text('From your latest AI detection').wait_for()
    assert page.get_by_label('Material').first.input_value() == 'cardboard'
    page.get_by_label('Smart recycling recommendation').get_by_text('Blue bin — dry waste').wait_for()
    page.get_by_label('Material').first.select_option('battery')
    page.get_by_label('Smart recycling recommendation').get_by_text('Domestic hazardous waste').wait_for()
    page.locator('aside').get_by_role('link', name='My Recycling').click()
    page.wait_for_url('**/dashboard/my-recycling')
    page.locator('tbody tr', has_text='Scrap dealer / kabadiwala').get_by_text('1.5 kg').wait_for()
    page.get_by_role('tab', name='Goals').click()
    page.get_by_label('Material').select_option('cardboard'); page.get_by_label('Target (kg)').fill('2')
    page.get_by_role('button', name='Set goal').click()
    page.get_by_text('cardboard: 1.5 / 2 kg').wait_for()
    page.get_by_text('75%').wait_for()
    page.get_by_role('tab', name='AI Corrections').click()
    page.get_by_text('My AI corrections').wait_for()
    page.get_by_role('tab', name='Monthly Report').click()
    page.get_by_text('Logged as recycled').wait_for()
    page.get_by_text('cardboard: 1.5 kg (3 items)').wait_for()
    with page.expect_download() as d:
        page.get_by_role('button', name='Download PDF report').click()
    assert d.value.suggested_filename.startswith('ecovision_my_report_') and open(d.value.path(), 'rb').read(4) == b'%PDF'
    page.get_by_role('tab', name='Recycling Log').click()
    page.once('dialog', lambda dl: dl.accept())
    page.get_by_role('button', name='Delete entry').first.click()
    page.get_by_text('Nothing logged yet').wait_for()
