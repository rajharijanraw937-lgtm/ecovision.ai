"""Tests for recycling guide content, region fallback, and item search."""
import pytest
import json


@pytest.fixture
def app():
    from app import create_app, db
    from database.guides import ALL_GUIDES, ALL_CATEGORIES
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        from app.models.waste_category import WasteCategory, RecyclingGuide
        for cat_data in ALL_CATEGORIES:
            db.session.add(WasteCategory(**cat_data))
        db.session.commit()
        for cat_name, guide_data in ALL_GUIDES.items():
            cat = WasteCategory.query.filter_by(name=cat_name).first()
            db.session.add(RecyclingGuide(category_id=cat.id, **guide_data))
        db.session.commit()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_guide_has_new_fields(client):
    res = client.get('/api/recycling/guides/plastic')
    data = json.loads(res.data)['data']
    guide = data['guides'][0]
    for field in ['items_included', 'can_recycle', 'cannot_recycle', 'common_mistakes',
                  'disposal_locations', 'region_notes', 'sources']:
        assert field in guide


def test_region_fallback_to_general(client):
    res = client.get('/api/recycling/guides/plastic?region=XX')
    guide = json.loads(res.data)['data']['guides'][0]
    assert guide['region'] == 'general'
    assert guide['local_notes'] == guide['region_notes']['general']


def test_region_india(client):
    res = client.get('/api/recycling/guides/battery?region=IN')
    guide = json.loads(res.data)['data']['guides'][0]
    assert guide['region'] == 'IN'
    assert 'Battery Waste Management Rules' in guide['local_notes']


def test_unknown_category_404(client):
    res = client.get('/api/recycling/guides/unknown')
    assert res.status_code == 404


def test_search_pizza_box_maps_to_cardboard(client):
    res = client.get('/api/recycling/search?q=pizza box')
    results = json.loads(res.data)['data']
    assert any(r['category'] == 'cardboard' for r in results)


def test_search_battery_maps_to_battery(client):
    res = client.get('/api/recycling/search?q=battery')
    results = json.loads(res.data)['data']
    assert any(r['category'] == 'battery' for r in results)


def test_search_unknown_item_returns_empty(client):
    res = client.get('/api/recycling/search?q=zzznonexistentitem')
    results = json.loads(res.data)['data']
    assert results == []


def test_every_category_has_a_guide(client):
    from database.guides import ALL_GUIDES, ALL_CATEGORIES
    assert {c['name'] for c in ALL_CATEGORIES} == set(ALL_GUIDES)
    assert 'rubber' in ALL_GUIDES and len(ALL_GUIDES) == 11
