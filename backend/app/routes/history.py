"""Prediction history: search/filter/sort, detail, image, weight, delete, clear-all. Owner-only access."""
import os
from datetime import datetime, timedelta
from flask import Blueprint, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.prediction import Prediction
from app.utils.helpers import success_response, error_response, paginate_query, log_activity
from app.services.history_status import recycling_status, disposal_text

blueprint = Blueprint('history', __name__)
URL_PREFIX = '/api/history'
SORTS = {'newest': Prediction.created_at.desc(), 'oldest': Prediction.created_at.asc(), 'confidence': Prediction.confidence.desc()}


def _uid():
    return int(get_jwt_identity())


def _own(pid):
    return Prediction.query.filter_by(id=pid, user_id=_uid()).first()


def serialize(p):
    d = p.to_dict()
    d['status'] = recycling_status(p.predicted_category)
    d['disposal'] = disposal_text(p.predicted_category)
    d['has_image'] = bool(p.image_path and os.path.exists(p.image_path))
    return d


def _date(value, end=False):
    try:
        d = datetime.fromisoformat(value)
        return d + timedelta(days=1) if end and len(value) <= 10 else d
    except (TypeError, ValueError):
        return None


@blueprint.route('/', methods=['GET'])
@jwt_required()
def list_history():
    q = Prediction.query.filter_by(user_id=_uid())
    search = (request.args.get('search') or '').strip().lower()
    if search:
        q = q.filter(Prediction.predicted_category.ilike(f'%{search}%'))
    if request.args.get('category'):
        q = q.filter_by(predicted_category=request.args['category'])
    start, end = _date(request.args.get('from')), _date(request.args.get('to'), end=True)
    if start:
        q = q.filter(Prediction.created_at >= start)
    if end:
        q = q.filter(Prediction.created_at < end)
    q = q.order_by(SORTS.get(request.args.get('sort'), SORTS['newest']))
    page = paginate_query(q, request.args.get('page', 1, type=int), min(request.args.get('per_page', 20, type=int), 100))
    from app.models.feedback import PredictionFeedback
    ids = [p.id for p in page['items']]
    fb = {f.prediction_id: f for f in PredictionFeedback.query.filter(PredictionFeedback.prediction_id.in_(ids)).all()} if ids else {}
    page['items'] = [{**serialize(p), 'correction': {'category': fb[p.id].correct_category, 'status': fb[p.id].status} if p.id in fb else None}
                     for p in page['items']]
    return success_response('History retrieved', page)


@blueprint.route('/<int:pid>', methods=['GET'])
@jwt_required()
def detail(pid):
    p = _own(pid)
    return success_response('Prediction retrieved', serialize(p)) if p else error_response('Prediction not found', 404)


@blueprint.route('/<int:pid>/image', methods=['GET'])
@jwt_required()
def image(pid):
    p = _own(pid)
    # Only ever serve the path stored server-side at upload time; no user-supplied path reaches send_file.
    if not p or not p.image_path or not os.path.isfile(p.image_path):
        return error_response('Image not found', 404)
    return send_file(os.path.abspath(p.image_path))


@blueprint.route('/<int:pid>/weight', methods=['PUT'])
@jwt_required()
def set_weight(pid):
    p = _own(pid)
    if not p:
        return error_response('Prediction not found', 404)
    try:
        w = float((request.get_json() or {}).get('weight_kg'))
    except (TypeError, ValueError):
        return error_response('weight_kg must be a number', 422)
    if not 0 <= w <= 1000:
        return error_response('weight_kg must be between 0 and 1000', 422)
    p.weight_kg = w
    db.session.commit()
    return success_response('Weight saved', serialize(p))


@blueprint.route('/<int:pid>', methods=['DELETE'])
@jwt_required()
def delete_one(pid):
    p = _own(pid)
    if not p:
        return error_response('Prediction not found', 404)
    _remove_file(p)
    db.session.delete(p)
    db.session.commit()
    return success_response('Prediction deleted')


@blueprint.route('/', methods=['DELETE'])
@jwt_required()
def clear_all():
    if (request.get_json(silent=True) or {}).get('confirm') is not True:
        return error_response('Send {"confirm": true} to clear all history', 400)
    rows = Prediction.query.filter_by(user_id=_uid()).all()
    for p in rows:
        _remove_file(p)
        db.session.delete(p)
    db.session.commit()
    log_activity(_uid(), 'clear_history', 'prediction', None, {'count': len(rows)})
    return success_response(f'Deleted {len(rows)} records')


def _remove_file(p):
    # keep the anti-abuse fingerprint (re-uploading a deleted image must still earn no points), just unlink it
    from app.models.rewards import ImageFingerprint
    from app.models.feedback import PredictionFeedback
    ImageFingerprint.query.filter_by(prediction_id=p.id).update({'prediction_id': None})
    PredictionFeedback.query.filter_by(prediction_id=p.id).delete()
    if p.image_path and os.path.isfile(p.image_path):
        try:
            os.remove(p.image_path)
        except OSError:
            pass
