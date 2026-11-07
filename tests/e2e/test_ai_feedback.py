"""Camera guide box + "Not sure" handling + user corrections that immediately show the right guide."""
import numpy as np
import cv2
from conftest import ADMIN, go, new_user, sample_image


def test_camera_shows_guide_box_and_correction_flow(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/camera', 'Live Camera Detection')
    page.get_by_role('button', name='Start Camera').click()
    page.wait_for_function("() => { const v = document.querySelector('video'); return v && v.videoWidth > 0 }")
    page.get_by_text('Hold one item inside the white box').wait_for()
    box = page.locator('div.border-white\\/90')
    assert box.is_visible()
    page.get_by_role('button', name='Capture & Analyze').click()
    page.get_by_text('Last Result').wait_for(timeout=120000)
    if page.get_by_role('button', name='Wrong result? Tell us what it is').count():  # confident result: picker is collapsed
        page.get_by_role('button', name='Wrong result? Tell us what it is').click()
    page.get_by_role('button', name='rubber', exact=True).click()
    page.fill('input[placeholder^="Optional: what is it?"]', 'rubber slipper')
    page.get_by_role('button', name='Save & show guide').click()
    page.get_by_text('Thanks — saved as').wait_for()
    page.get_by_text('Rubber Items and Waste Tyres').wait_for()
    page.get_by_role('button', name='Stop Camera').click()


def test_unfamiliar_image_says_not_sure_and_offers_picker(page_factory, tmp_path):
    rng = np.random.default_rng(3)
    noise = tmp_path / 'noise.jpg'
    cv2.imwrite(str(noise), (rng.random((300, 300, 3)) * 255).astype(np.uint8))  # nothing the model was trained on
    page = page_factory(new_user())
    go(page, '/dashboard/detect', 'Analyze Waste')
    page.set_input_files('input[type=file]', str(noise))
    page.get_by_role('button', name='Analyze Waste').click()
    page.get_by_text('Low Confidence Result').wait_for(timeout=60000)
    page.get_by_text('Not sure what this is? Pick the material').wait_for()
    assert page.get_by_role('button', name='Find Recycling Centres').count() == 0
    page.get_by_role('button', name='Something else').click()
    page.get_by_role('button', name='Save & show guide').click()
    page.get_by_text('Thanks — saved as').wait_for()


def test_correction_reaches_admin_queue(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/detect', 'Analyze Waste')
    page.set_input_files('input[type=file]', sample_image('plastic', 11))
    page.get_by_role('button', name='Analyze Waste').click()
    page.get_by_text(__import__('re').compile('Detection Complete|Low Confidence Result')).wait_for(timeout=60000)
    if page.get_by_role('button', name='Wrong result? Tell us what it is').count():
        page.get_by_role('button', name='Wrong result? Tell us what it is').click()
    page.get_by_role('button', name='rubber', exact=True).click()
    page.get_by_role('button', name='Save & show guide').click()
    page.get_by_text('Thanks — saved as').wait_for()
    admin = page_factory(ADMIN)
    go(admin, '/admin/feedback', 'Where users say the AI was wrong')
    admin.get_by_text('rubber').first.wait_for()
