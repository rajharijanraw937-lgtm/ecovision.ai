"""Correct a wrong AI result; admins review corrections (see feedback_admin.py)."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.prediction import Prediction
from app.models.feedback import PredictionFeedback
from app.utils.helpers import success_response, error_response

blueprint = Blueprint('feedback', __name__)
URL_PREFIX = '/api/feedback'
CHOICES = ('plastic', 'paper', 'cardboard', 'metal', 'glass', 'organic', 'textile', 'rubber', 'battery', 'e_waste', 'trash', 'other')


@blueprint.route('/choices', methods=['GET'])
def choices():
    return success_response('Choices', list(CHOICES))


@blueprint.route('', methods=['POST'])
@jwt_required()
def submit():
    uid = int(get_jwt_identity())
    d = request.get_json() or {}
    correct = d.get('correct_category')
    if correct not in CHOICES:
        return error_response(f"correct_category must be one of: {', '.join(CHOICES)}", 422)
    p = Prediction.query.filter_by(id=d.get('prediction_id'), user_id=uid).first()
    if not p:
        return error_response('Prediction not found', 404)
    fb = PredictionFeedback.query.filter_by(prediction_id=p.id).first() or PredictionFeedback(prediction_id=p.id, user_id=uid)
    fb.predicted_category, fb.correct_category = p.predicted_category, correct
    fb.note = (d.get('note') or '').strip()[:300] or None
    fb.status, fb.review_note, fb.reviewed_by, fb.reviewed_at, fb.in_dataset = 'new', None, None, None, False
    db.session.add(fb)
    db.session.commit()
    from app.services.notification_service import notify_admins
    notify_admins(f'AI correction: {p.predicted_category} → {correct}', fb.note, '/admin/feedback')
    guide = None if correct == 'other' else correct
    return success_response('Thanks! Your correction helps improve the AI.', {**fb.to_dict(), 'guide_category': guide}, 201)


@blueprint.route('/mine/<int:prediction_id>', methods=['GET'])
@jwt_required()
def mine(prediction_id):
    fb = PredictionFeedback.query.filter_by(prediction_id=prediction_id, user_id=int(get_jwt_identity())).first()
    return success_response('Feedback', fb.to_dict() if fb else None)


@blueprint.route('/mine', methods=['GET'])
@jwt_required()
def mine_all():
    """All of my corrections with their review status (new / approved / rejected)."""
    rows = PredictionFeedback.query.filter_by(user_id=int(get_jwt_identity())).order_by(PredictionFeedback.created_at.desc()).limit(200).all()
    return success_response('My corrections', [f.to_dict() for f in rows])
