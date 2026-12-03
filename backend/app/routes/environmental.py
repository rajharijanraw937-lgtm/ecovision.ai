from app.utils.timefmt import local_now
from datetime import datetime, timedelta
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.environmental import EnvironmentalRecord
from app.models.impact_goal import ImpactGoal
from app.utils.helpers import success_response, error_response
from app.services import insights_impact as ii

environmental_bp = Blueprint('environmental', __name__)
METHODS = ('recycling_centre', 'scrap_dealer', 'municipal_collection', 'drop_off_bin', 'composted', 'reused', 'other')
MATERIALS = ('plastic', 'paper', 'cardboard', 'metal', 'glass', 'organic', 'textile', 'rubber', 'battery', 'trash')


def _uid():
    return int(get_jwt_identity())


def _range():
    try:
        start = datetime.fromisoformat(request.args['from']) if request.args.get('from') else None
        end = datetime.fromisoformat(request.args['to']) + timedelta(days=1) if request.args.get('to') else None
        return start, end
    except ValueError:
        return None, None


@environmental_bp.route('/impact', methods=['GET'])
@jwt_required()
def get_impact():
    uid = _uid()
    start, end = _range()
    goal = ImpactGoal.query.filter_by(user_id=uid).first()
    this_month = ii.impact(uid, ii.month_start(local_now()))
    return success_response('Impact retrieved', {
        **ii.impact(uid, start, end),
        'monthly': ii.monthly_series(uid),
        'goal': {'monthly_kg_goal': goal.monthly_kg_goal if goal else None, 'this_month_kg': this_month['total_kg']},
        'methodology': ii.methodology(),
    })


@environmental_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_summary():
    """Backward-compatible summary; now backed by the cited WARM factors."""
    return get_impact()


@environmental_bp.route('/goal', methods=['PUT'])
@jwt_required()
def set_goal():
    uid = _uid()
    try:
        kg = float((request.get_json() or {}).get('monthly_kg_goal'))
    except (TypeError, ValueError):
        return error_response('monthly_kg_goal must be a number', 422)
    if not 0 < kg <= 10000:
        return error_response('Goal must be between 0 and 10000 kg', 422)
    goal = ImpactGoal.query.filter_by(user_id=uid).first() or ImpactGoal(user_id=uid)
    goal.monthly_kg_goal = kg
    db.session.add(goal)
    db.session.commit()
    return success_response('Goal saved', goal.to_dict())


@environmental_bp.route('/records', methods=['POST'])
@jwt_required()
def add_record():
    data = request.get_json() or {}
    if data.get('category') not in MATERIALS:
        return error_response(f"category must be one of: {', '.join(MATERIALS)}", 422)
    try:
        kg = float(data.get('weight_kg'))
    except (TypeError, ValueError):
        return error_response('weight_kg must be a number', 422)
    if not 0 < kg <= 1000:
        return error_response('weight_kg must be between 0 and 1000', 422)
    method = data.get('method') or None
    if method and method not in METHODS:
        return error_response(f"method must be one of: {', '.join(METHODS)}", 422)
    try:
        qty = int(data['quantity']) if data.get('quantity') not in (None, '') else None
        when = datetime.fromisoformat(data['disposed_on']) if data.get('disposed_on') else datetime.utcnow()
    except (TypeError, ValueError):
        return error_response('quantity must be a whole number and disposed_on a date (YYYY-MM-DD)', 422)
    if (qty is not None and not 0 < qty <= 10000) or when.date() > local_now().date():
        return error_response('quantity must be 1-10000 and the disposal date cannot be in the future', 422)
    record = EnvironmentalRecord(user_id=_uid(), category=data['category'], weight_kg=kg, notes=(data.get('notes') or '')[:500],
                                 method=method, quantity=qty, recorded_at=when, prediction_id=data.get('prediction_id'))
    db.session.add(record)
    db.session.commit()
    return success_response('Recycling logged', record.to_dict(), 201)


@environmental_bp.route('/records/<int:record_id>', methods=['DELETE'])
@jwt_required()
def delete_record(record_id):
    record = EnvironmentalRecord.query.filter_by(id=record_id, user_id=_uid()).first()
    if not record:
        return error_response('Record not found', 404)
    db.session.delete(record)
    db.session.commit()
    return success_response('Record deleted')


@environmental_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    records = EnvironmentalRecord.query.filter_by(user_id=_uid()).order_by(EnvironmentalRecord.recorded_at.desc()).limit(100).all()
    return success_response('History retrieved', [r.to_dict() for r in records])
