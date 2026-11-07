from flask import Blueprint, request
from app.models.waste_category import WasteCategory, RecyclingGuide
from app.utils.helpers import success_response, error_response
from app.services.item_index import search_items

recycling_bp = Blueprint('recycling', __name__)


@recycling_bp.route('/guides', methods=['GET'])
def get_guides():
    categories = WasteCategory.query.all()
    return success_response('Guides retrieved', [c.to_dict() for c in categories])


@recycling_bp.route('/guides/<string:category>', methods=['GET'])
def get_guide_by_category(category):
    cat = WasteCategory.query.filter_by(name=category.lower()).first()
    if not cat:
        return error_response('Category not found', 404)
    region = request.args.get('region')
    guides = RecyclingGuide.query.filter_by(category_id=cat.id).all()
    return success_response('Guide retrieved', {
        'category': cat.to_dict(),
        'guides': [g.to_dict(region=region) for g in guides]
    })


@recycling_bp.route('/search', methods=['GET'])
def search_recycling_items():
    query = request.args.get('q', '')
    if not query.strip():
        return success_response('No query provided', [])
    matches = search_items(query)
    results = []
    for m in matches:
        cat = WasteCategory.query.filter_by(name=m['category']).first()
        results.append({
            'item': m['item'],
            'category': m['category'],
            'category_display': cat.display_name if cat else m['category'].title(),
            'note': m['note'],
        })
    return success_response('Search results', results)
