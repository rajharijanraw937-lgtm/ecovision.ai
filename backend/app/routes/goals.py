"""Personal monthly recycling goals; progress = kg logged with "I Recycled This" in that month."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from app import db
from app.models.recycling_goal import RecyclingGoal
from app.models.environmental import EnvironmentalRecord
from app.routes.environmental import MATERIALS
from app.services import month_range
from app.utils.helpers import success_response, error_response

blueprint = Blueprint('goals', __name__)
URL_PREFIX = '/api/goals'


def logged_kg(uid, start, end, material=None):
    q = db.session.query(func.coalesce(func.sum(EnvironmentalRecord.weight_kg), 0.0)).filter(
        EnvironmentalRecord.user_id == uid, EnvironmentalRecord.recorded_at >= start, EnvironmentalRecord.recorded_at < end)
    if material:
        q = q.filter(EnvironmentalRecord.category == material)
    return round(float(q.scalar()), 3)


def with_progress(uid, goals, start, end):
    out = []
    for g in goals:
        done = logged_kg(uid, start, end, g.material)
        out.append({**g.to_dict(), 'done_kg': done, 'percent': min(100, round(done / g.target_kg * 100)), 'achieved': done >= g.target_kg})
    return out


@blueprint.route('', methods=['GET'])
@jwt_required()
def list_goals():
    uid, rng = int(get_jwt_identity()), month_range.parse(request.args.get('month'))
    if not rng:
        return error_response('month must be YYYY-MM', 422)
    month = rng[0].strftime('%Y-%m')
    goals = RecyclingGoal.query.filter_by(user_id=uid, month=month).order_by(RecyclingGoal.id).all()
    return success_response('Goals', {'month': month, 'goals': with_progress(uid, goals, *rng)})


@blueprint.route('', methods=['POST'])
@jwt_required()
def add_goal():
    uid, d = int(get_jwt_identity()), request.get_json() or {}
    rng = month_range.parse(d.get('month'))
    material = d.get('material') or None
    if not rng:
        return error_response('month must be YYYY-MM', 422)
    if material and material not in MATERIALS:
        return error_response(f"material must be one of: {', '.join(MATERIALS)}", 422)
    try:
        kg = float(d.get('target_kg'))
    except (TypeError, ValueError):
        return error_response('target_kg must be a number', 422)
    if not 0 < kg <= 10000:
        return error_response('Target must be between 0 and 10000 kg', 422)
    month = rng[0].strftime('%Y-%m')
    g = RecyclingGoal.query.filter_by(user_id=uid, month=month, material=material).first() or RecyclingGoal(user_id=uid, month=month, material=material)
    g.target_kg = kg
    db.session.add(g)
    db.session.commit()
    return success_response('Goal saved', with_progress(uid, [g], *rng)[0], 201)


@blueprint.route('/<int:gid>', methods=['DELETE'])
@jwt_required()
def delete_goal(gid):
    g = RecyclingGoal.query.filter_by(id=gid, user_id=int(get_jwt_identity())).first()
    if not g:
        return error_response('Goal not found', 404)
    db.session.delete(g)
    db.session.commit()
    return success_response('Goal deleted')
