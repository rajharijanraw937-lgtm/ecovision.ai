"""Community challenges: list with real progress, join, leave."""
from datetime import datetime
from flask import Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.prediction import Prediction
from app.models.community_challenge import Challenge, ChallengeParticipant
from app.utils.helpers import success_response, error_response

blueprint = Blueprint('community_challenges', __name__)
URL_PREFIX = '/api/community/challenges'


def challenge_progress(ch):
    """Confident detections by joined users inside the challenge window (optionally one category)."""
    user_ids = [p.user_id for p in ch.participants]
    if not user_ids:
        return 0
    q = Prediction.query.filter(Prediction.user_id.in_(user_ids), Prediction.is_confident.is_(True),
                                Prediction.created_at >= ch.start_date, Prediction.created_at <= ch.end_date)
    if ch.target_category:
        q = q.filter(Prediction.predicted_category == ch.target_category)
    return q.count()


def serialize(ch, uid):
    joined = ch.participants.filter_by(user_id=uid).first() is not None
    return ch.to_dict(progress=challenge_progress(ch), joined=joined)


@blueprint.route('/', methods=['GET'])
@jwt_required()
def list_challenges():
    uid = int(get_jwt_identity())
    rows = Challenge.query.filter(Challenge.end_date >= datetime.utcnow()).order_by(Challenge.end_date.asc()).all()
    return success_response('Challenges retrieved', [serialize(c, uid) for c in rows])


@blueprint.route('/<int:challenge_id>/join', methods=['POST'])
@jwt_required()
def join(challenge_id):
    uid = int(get_jwt_identity())
    ch = Challenge.query.get_or_404(challenge_id)
    if ch.end_date < datetime.utcnow():
        return error_response('This challenge has ended', 400)
    if ch.participants.filter_by(user_id=uid).first():
        return error_response('Already joined', 409)
    db.session.add(ChallengeParticipant(challenge_id=challenge_id, user_id=uid))
    db.session.commit()
    return success_response('Joined challenge', serialize(ch, uid))


@blueprint.route('/<int:challenge_id>/join', methods=['DELETE'])
@jwt_required()
def leave(challenge_id):
    uid = int(get_jwt_identity())
    ch = Challenge.query.get_or_404(challenge_id)
    p = ch.participants.filter_by(user_id=uid).first()
    if not p:
        return error_response('You have not joined this challenge', 404)
    db.session.delete(p)
    db.session.commit()
    return success_response('Left challenge', serialize(ch, uid))
