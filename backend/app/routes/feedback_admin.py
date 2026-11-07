"""Admin review of user corrections: approve/reject, and curate approved ones into a
dataset folder for a future, manual retraining run (ml/training is never triggered here)."""
import os
import shutil
from datetime import datetime
from collections import Counter
from flask import Blueprint, request
from app import db
from app.models.user import User
from app.models.prediction import Prediction
from app.models.feedback import PredictionFeedback
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, paginate_query, log_activity

blueprint = Blueprint('feedback_admin', __name__)
URL_PREFIX = '/api/feedback/admin'

CURATED_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 'ml', 'datasets', 'curated')


def _row(fb):
    p = Prediction.query.get(fb.prediction_id)
    u = User.query.get(fb.user_id)
    reviewer = User.query.get(fb.reviewed_by) if fb.reviewed_by else None
    return {**fb.to_dict(),
            'confidence': round(p.confidence * 100, 2) if p and p.confidence else None,
            'user_email': u.email if u else None,
            'reviewer_email': reviewer.email if reviewer else None}


@blueprint.route('', methods=['GET'])
@admin_required
def admin_list(admin):
    q = PredictionFeedback.query.order_by(PredictionFeedback.created_at.desc())
    status = request.args.get('status')
    if status in ('new', 'approved', 'rejected'):
        q = q.filter_by(status=status)
    page = paginate_query(q, request.args.get('page', 1, type=int), 50)
    page['items'] = [_row(f) for f in page['items']]
    pairs = Counter((f.predicted_category, f.correct_category) for f in PredictionFeedback.query.all())
    page['confusions'] = [{'predicted': a, 'actual': b, 'count': n} for (a, b), n in pairs.most_common(10)]
    return success_response('Feedback', page)


@blueprint.route('/<int:fid>/review', methods=['POST'])
@admin_required
def review(admin, fid):
    fb = PredictionFeedback.query.get_or_404(fid)
    d = request.get_json() or {}
    decision = d.get('decision')
    note = (d.get('note') or '').strip()[:500]
    if decision not in ('approve', 'reject'):
        return error_response("decision is required and must be 'approve' or 'reject'", 422)
    if decision == 'reject' and not note:
        return error_response('A review note is required when rejecting a correction', 422)
    fb.status = 'approved' if decision == 'approve' else 'rejected'
    fb.review_note = note or None
    fb.reviewed_by = admin.id
    fb.reviewed_at = datetime.utcnow()
    db.session.commit()
    log_activity(admin.id, f'feedback_{fb.status}', 'prediction_feedback', fb.id, {'note': note} if note else None)
    from app.services.notification_service import notify
    if fb.status == 'approved':
        title, body = 'Your correction was approved', f"Thanks — we agreed this was {fb.correct_category.replace('_', ' ')}."
    else:
        title, body = 'Your correction was not approved', 'Our team reviewed your correction and did not apply it.'
    if note:
        body = f"{body} Note: {note}"
    notify(fb.user_id, 'info', title, body, f'/dashboard/history/{fb.prediction_id}')
    return success_response('Reviewed', _row(fb))


@blueprint.route('/<int:fid>/dataset', methods=['POST'])
@admin_required
def add_to_dataset(admin, fid):
    fb = PredictionFeedback.query.get_or_404(fid)
    if fb.status != 'approved':
        return error_response('Only approved corrections can be added to the curated dataset', 409)
    if fb.in_dataset:
        return success_response('Already in the curated dataset', _row(fb))
    p = Prediction.query.get(fb.prediction_id)
    if not p or not p.image_path or not os.path.isfile(p.image_path):
        return error_response('Original image is no longer available', 404)
    ext = os.path.splitext(p.image_path)[1] or '.jpg'
    dest_dir = os.path.join(CURATED_ROOT, fb.correct_category)
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copyfile(p.image_path, os.path.join(dest_dir, f'fb{fb.id}{ext}'))
    fb.in_dataset = True
    db.session.commit()
    log_activity(admin.id, 'feedback_add_to_dataset', 'prediction_feedback', fb.id)
    return success_response('Added to curated dataset', _row(fb))


@blueprint.route('/dataset-summary', methods=['GET'])
@admin_required
def dataset_summary(admin):
    counts = {}
    if os.path.isdir(CURATED_ROOT):
        for name in sorted(os.listdir(CURATED_ROOT)):
            path = os.path.join(CURATED_ROOT, name)
            if os.path.isdir(path):
                counts[name] = len([f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))])
    return success_response('Curated dataset summary', {
        'counts': counts, 'total': sum(counts.values()),
        'note': 'Retraining is manual (see ml/training) and is never triggered automatically.'
    })
