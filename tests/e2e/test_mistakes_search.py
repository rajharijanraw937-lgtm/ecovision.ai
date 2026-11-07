"""Common Mistakes search: words anywhere, item lookup from the recycling guide, honest empty state."""
from conftest import go, new_user


def test_mistakes_search(page_factory):
    page = page_factory(new_user())
    go(page, '/dashboard/mistakes', 'Common Recycling Mistakes')
    box = page.get_by_placeholder('Search mistakes (e.g. pizza, battery, bag)...')
    for q, expect in [('pizza', 'Recycling greasy cardboard and pizza boxes'), ('rinse', 'Putting dirty plastic containers in recycling'),
                      ('tyre', 'How to dispose of “tyre”'), ('bottle', 'How to dispose of “bottle”')]:
        box.fill(q)
        page.get_by_text(expect).first.wait_for()
    box.fill('zzqxw')
    page.get_by_text('Nothing found for "zzqxw"').wait_for()
