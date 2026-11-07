"""Admin waste-category management: create, edit, delete categories and edit their recycling instructions."""
import re
from flask import Blueprint, request
from app import db
from app.models.waste_category import WasteCategory, RecyclingGuide
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, log_activity

blueprint = Blueprint('admin_categories', __name__)
URL_PREFIX = '/api/admin/categories'
LIST_FIELDS = ('items_included', 'can_recycle', 'cannot_recycle', 'preparation_steps', 'what_to_avoid',
               'common_mistakes', 'disposal_locations', 'recycled_products', 'sources')
TEXT_FIELDS = ('material_type', 'where_to_recycle', 'environmental_benefits')


def _row(cat):
    guide = RecyclingGuide.query.filter_by(category_id=cat.id).first()
    return {**cat.to_dict(), 'guide': guide.to_dict() if guide else None}


def _apply(cat, d):
    for f in ('display_name', 'description', 'color_code', 'icon'):
        if f in d:
            setattr(cat, f, (d[f] or '').strip()[:500] or None)
    if 'is_recyclable' in d:
        cat.is_recyclable = bool(d['is_recyclable'])
    g = d.get('guide')
    if g is None:
        return
    guide = RecyclingGuide.query.filter_by(category_id=cat.id).first() or RecyclingGuide(category_id=cat.id)
    for f in LIST_FIELDS:
        if f in g:
            items = g[f] if isinstance(g[f], list) else str(g[f]).split('\n')
            setattr(guide, f, [str(x).strip() for x in items if str(x).strip()])
    for f in TEXT_FIELDS:
        if f in g:
            setattr(guide, f, (g[f] or '').strip() or None)
    if 'region_notes' in g and isinstance(g['region_notes'], dict):
        guide.region_notes = {k: v.strip() for k, v in g['region_notes'].items() if isinstance(v, str) and v.strip()}
    guide.is_recyclable = cat.is_recyclable
    db.session.add(guide)


@blueprint.route('', methods=['GET'])
@admin_required
def list_categories(admin):
    return success_response('Categories', [_row(c) for c in WasteCategory.query.order_by(WasteCategory.id).all()])


@blueprint.route('', methods=['POST'])
@admin_required
def create(admin):
    d = request.get_json() or {}
    name = re.sub(r'[^a-z0-9_]', '_', (d.get('name') or '').strip().lower())
    if not name or not (d.get('display_name') or '').strip():
        return error_response('name and display_name are required', 422)
    if WasteCategory.query.filter_by(name=name).first():
        return error_response('A category with this name already exists', 409)
    cat = WasteCategory(name=name, display_name=d['display_name'].strip(), color_code=d.get('color_code') or '#16a34a', is_recyclable=True)
    db.session.add(cat)
    db.session.flush()
    _apply(cat, {**d, 'guide': d.get('guide') or {'material_type': cat.display_name}})
    db.session.commit()
    log_activity(admin.id, 'admin_create_category', 'waste_category', cat.id)
    return success_response('Category created', _row(cat), 201)


@blueprint.route('/<int:cid>', methods=['PUT'])
@admin_required
def update(admin, cid):
    cat = WasteCategory.query.get_or_404(cid)
    _apply(cat, request.get_json() or {})
    db.session.commit()
    log_activity(admin.id, 'admin_update_category', 'waste_category', cid)
    return success_response('Category updated', _row(cat))


@blueprint.route('/<int:cid>', methods=['DELETE'])
@admin_required
def delete(admin, cid):
    cat = WasteCategory.query.get_or_404(cid)
    RecyclingGuide.query.filter_by(category_id=cid).delete()
    db.session.delete(cat)
    db.session.commit()
    log_activity(admin.id, 'admin_delete_category', 'waste_category', cid, {'name': cat.name})
    return success_response('Category deleted (past predictions keep their label)')
