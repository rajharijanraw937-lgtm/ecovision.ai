"""Users suggest kabadiwalas / centres missing from the map; they stay hidden until an admin verifies them."""
from datetime import datetime, timedelta
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.recycling_centre import RecyclingCentre, CentreMaterial
from app.utils.helpers import success_response, error_response, log_activity
from app.services.community_moderation import validate_content
from app.models.user import User

blueprint = Blueprint('place_suggestions', __name__)
URL_PREFIX = '/api/places/suggestions'
MAX_PER_DAY = 5
MATERIALS = ('Plastic', 'Paper', 'Cardboard', 'Metal', 'Glass', 'E-waste', 'Batteries', 'Textile', 'Organic', 'Scrap (kabadiwala)')


def _tag(uid):
    return f'user_suggestion:{uid}'


def _dict(c):
    d = c.to_dict()
    d['status'] = 'verified' if c.is_verified else 'pending review'
    return d


@blueprint.route('', methods=['POST'])
@jwt_required()
def suggest():
    uid = int(get_jwt_identity())
    d = request.get_json() or {}
    name = (d.get('name') or '').strip()
    try:
        lat, lon = float(d.get('latitude')), float(d.get('longitude'))
    except (TypeError, ValueError):
        return error_response('A map location is required (click the map or use your location)', 422)
    if not 2 <= len(name) <= 200:
        return error_response('Name is required (2-200 characters)', 422)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return error_response('Invalid coordinates', 422)
    materials = [m for m in (d.get('materials') or []) if m in MATERIALS]
    if not materials:
        return error_response('Choose at least one accepted material', 422)
    problem = validate_content(f"{name} {d.get('address') or ''} {d.get('notes') or ''}", User.query.get(uid))
    if problem:
        return error_response(problem, 422)
    since = datetime.utcnow() - timedelta(days=1)
    if RecyclingCentre.query.filter(RecyclingCentre.data_source == _tag(uid), RecyclingCentre.created_at >= since).count() >= MAX_PER_DAY:
        return error_response(f'You can suggest up to {MAX_PER_DAY} places per day', 429)
    c = RecyclingCentre(name=name, address=(d.get('address') or '').strip()[:500] or None, city=(d.get('city') or '').strip()[:100] or None,
                        latitude=lat, longitude=lon, phone=(d.get('phone') or '').strip()[:20] or None,
                        opening_hours={'notes': (d.get('opening_hours') or '').strip()[:200]} if d.get('opening_hours') else None,
                        is_verified=False, data_source=_tag(uid))
    db.session.add(c)
    db.session.flush()
    for m in materials:
        db.session.add(CentreMaterial(centre_id=c.id, material_name=m))
    db.session.commit()
    log_activity(uid, 'suggest_place', 'recycling_centre', c.id)
    from app.services.notification_service import notify_admins
    notify_admins(f'New place to verify: {c.name}', f"{c.address or ''} {c.city or ''}".strip() or None, '/admin/centres')
    return success_response('Thanks! Your suggestion will appear on the map after an admin verifies it.', _dict(c), 201)


@blueprint.route('/mine', methods=['GET'])
@jwt_required()
def mine():
    rows = RecyclingCentre.query.filter_by(data_source=_tag(int(get_jwt_identity()))).order_by(RecyclingCentre.created_at.desc()).all()
    return success_response('Your suggestions', [_dict(c) for c in rows])


@blueprint.route('/materials', methods=['GET'])
def materials():
    return success_response('Materials', list(MATERIALS))
