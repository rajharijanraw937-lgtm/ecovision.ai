"""Admin prediction management: filter all predictions, view detail + image + user correction, delete."""
import os
from datetime import datetime, timedelta
from flask import Blueprint, request, send_file
from app import db
from app.models.user import User
from app.models.prediction import Prediction
from app.models.feedback import PredictionFeedback
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, paginate_query, log_activity

blueprint = Blueprint('admin_predictions', __name__)
URL_PREFIX = '/api/admin/predictions-manage'


def _row(p, emails):
    fb = PredictionFeedback.query.filter_by(prediction_id=p.id).first()
    return {**p.to_dict(), 'user_id': p.user_id, 'user_email': emails.get(p.user_id),
            'has_image': bool(p.image_path and os.path.isfile(p.image_path)), 'correction': fb.correct_category if fb else None}


@blueprint.route('', methods=['GET'])
@admin_required
def list_predictions(admin):
    a = request.args
    q = Prediction.query
    if a.get('category'):
        q = q.filter(Prediction.predicted_category == a['category'])
    if a.get('source') in ('upload', 'camera'):
        q = q.filter(Prediction.source == a['source'])
    if a.get('confident') in ('yes', 'no'):
        q = q.filter(Prediction.is_confident.is_(a['confident'] == 'yes'))
    if a.get('corrected') == 'yes':
        q = q.join(PredictionFeedback, PredictionFeedback.prediction_id == Prediction.id)
    if a.get('user'):
        q = q.join(User, User.id == Prediction.user_id).filter(User.email.ilike(f"%{a['user'].strip()}%"))
    try:
        if a.get('from'):
            q = q.filter(Prediction.created_at >= datetime.fromisoformat(a['from']))
        if a.get('to'):
            q = q.filter(Prediction.created_at < datetime.fromisoformat(a['to']) + timedelta(days=1))
    except ValueError:
        return error_response('Dates must be YYYY-MM-DD', 422)
    page = paginate_query(q.order_by(Prediction.created_at.desc()), a.get('page', 1, type=int), 25)
    emails = dict(db.session.query(User.id, User.email).filter(User.id.in_({p.user_id for p in page['items']})).all())
    page['items'] = [_row(p, emails) for p in page['items']]
    return success_response('Predictions', page)


@blueprint.route('/<int:pid>/image', methods=['GET'])
@admin_required
def image(admin, pid):
    p = Prediction.query.get_or_404(pid)
    if not p.image_path or not os.path.isfile(p.image_path):
        return error_response('Image not found', 404)
    return send_file(os.path.abspath(p.image_path))


@blueprint.route('/<int:pid>', methods=['DELETE'])
@admin_required
def delete(admin, pid):
    p = Prediction.query.get_or_404(pid)
    from app.routes.history import _remove_file
    _remove_file(p)
    db.session.delete(p)
    db.session.commit()
    log_activity(admin.id, 'admin_delete_prediction', 'prediction', pid)
    return success_response('Prediction deleted')
