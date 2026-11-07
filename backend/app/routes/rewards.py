"""Rewards/gamification API: summary, history, challenges, leaderboard, quiz, preferences."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.rewards import PointsLedger
from app.models.preference import UserPreference
from app.models.quiz import QuizQuestion
from app.utils.helpers import success_response, error_response, paginate_query
from app.services.rewards_service import build_summary, get_rules, submit_quiz
from app.services.rewards_challenges import get_challenges_status
from app.services.rewards_leaderboard import get_leaderboard

blueprint = Blueprint('rewards', __name__)
URL_PREFIX = '/api/rewards'


@blueprint.route('/summary', methods=['GET'])
@jwt_required()
def summary():
    user_id = int(get_jwt_identity())
    return success_response('Rewards summary', build_summary(user_id))


@blueprint.route('/history', methods=['GET'])
@jwt_required()
def history():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    query = PointsLedger.query.filter_by(user_id=user_id).order_by(PointsLedger.created_at.desc())
    result = paginate_query(query, page)
    result['items'] = [e.to_dict() for e in result['items']]
    return success_response('Points history', result)


@blueprint.route('/challenges', methods=['GET'])
@jwt_required()
def challenges():
    user_id = int(get_jwt_identity())
    return success_response('Challenges', get_challenges_status(user_id))


@blueprint.route('/leaderboard', methods=['GET'])
@jwt_required()
def leaderboard():
    period = request.args.get('period', '30d')
    if period not in ('30d', 'all'):
        period = '30d'
    return success_response('Leaderboard', {'period': period, 'entries': get_leaderboard(period)})


@blueprint.route('/rules', methods=['GET'])
@jwt_required()
def rules():
    return success_response('Rules', get_rules())


@blueprint.route('/preferences', methods=['GET'])
@jwt_required()
def get_preferences():
    user_id = int(get_jwt_identity())
    return success_response('Preferences', UserPreference.get_or_create(user_id).to_dict())


@blueprint.route('/preferences', methods=['PUT'])
@jwt_required()
def update_preferences():
    user_id = int(get_jwt_identity())
    pref = UserPreference.get_or_create(user_id)
    data = request.get_json() or {}
    for field in ('leaderboard_opt_in', 'notify_daily_reminder', 'notify_challenges',
                  'notify_achievements', 'notify_events', 'notify_info', 'email_enabled', 'push_enabled', 'sms_enabled'):
        if field in data:
            setattr(pref, field, bool(data[field]))
    if 'notify_email' in data:
        from app.utils.validators import validate_email
        email = (data['notify_email'] or '').strip().lower()
        if email and not validate_email(email):
            return error_response('Invalid notification email address', 422)
        pref.notify_email = email or None
    db.session.commit()
    return success_response('Preferences updated', pref.to_dict())


@blueprint.route('/quiz-questions', methods=['GET'])
@jwt_required()
def quiz_questions():
    questions = QuizQuestion.query.order_by(QuizQuestion.id).limit(10).all()
    return success_response('Quiz questions', [q.to_dict() for q in questions])


@blueprint.route('/quiz-attempt', methods=['POST'])
@jwt_required()
def quiz_attempt():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    answers = data.get('answers') or {}
    if not answers:
        return error_response('No answers provided')
    err, result = submit_quiz(user_id, answers)
    if err:
        return error_response(err['error'], 422)
    return success_response('Quiz scored', result, 201)


@blueprint.route('/quiz-history', methods=['GET'])
@jwt_required()
def quiz_history():
    from app.models.quiz import QuizAttempt
    rows = QuizAttempt.query.filter_by(user_id=int(get_jwt_identity())).order_by(QuizAttempt.completed_at.desc()).limit(20).all()
    return success_response('Quiz history', [a.to_dict() for a in rows])
