"""Main rewards orchestration: the predict.py integration hook + summary builder."""
from datetime import datetime, timedelta
from app import db
from app.models.rewards import ImageFingerprint
from app.services.image_hash import compute_ahash, hamming_distance
from app.services.rewards_ledger import award_points, get_balance, get_points_since, \
    get_points_today, seconds_since_last_award, recent_entries
from app.services.rewards_rules import POINTS_CONFIDENT_DETECTION, DAILY_DETECTION_POINT_CAP, \
    MIN_SECONDS_BETWEEN_AWARDS, DUPLICATE_HAMMING_THRESHOLD, RULES
from app.services.rewards_badges import check_and_award_badges, next_badge_progress
from app.services.rewards_streak import compute_streaks
from app.services.rewards_challenges import get_challenges_status
from app.services.notification_service import notify


def _is_duplicate(user_id, ahash):
    existing = ImageFingerprint.query.filter_by(user_id=user_id).all()
    return any(hamming_distance(ahash, e.ahash) <= DUPLICATE_HAMMING_THRESHOLD for e in existing)


def on_prediction(prediction, filepath):
    """Called after a Prediction is saved. Fingerprints the image, applies
    anti-abuse checks, awards points, updates badges & challenges, and
    creates notifications for new badges. Returns a dict safe to embed in
    the API response; never raises (caller should still wrap in try/except)."""
    user_id = prediction.user_id
    outcome = {'points_awarded': 0, 'reason': None, 'new_badges': []}

    if not prediction.is_confident:
        outcome['reason'] = 'Low confidence detection: no points awarded.'
        award_points(user_id, 0, 'detection_low_confidence', 'prediction', prediction.id)
        return outcome

    ahash = compute_ahash(filepath)
    duplicate = _is_duplicate(user_id, ahash)
    db.session.add(ImageFingerprint(user_id=user_id, prediction_id=prediction.id, ahash=ahash))
    db.session.commit()

    if duplicate:
        outcome['reason'] = 'Duplicate image: no points awarded.'
        award_points(user_id, 0, 'detection_duplicate', 'prediction', prediction.id)
        return _after_confident(user_id, outcome)

    secs = seconds_since_last_award(user_id)
    if secs is not None and secs < MIN_SECONDS_BETWEEN_AWARDS:
        outcome['reason'] = 'Rate limited: please wait before earning more points.'
        return _after_confident(user_id, outcome)

    if get_points_today(user_id, positive_only_reason='detection') >= DAILY_DETECTION_POINT_CAP:
        outcome['reason'] = 'Daily detection point cap reached.'
        award_points(user_id, 0, 'detection_capped', 'prediction', prediction.id)
        return _after_confident(user_id, outcome)

    award_points(user_id, POINTS_CONFIDENT_DETECTION, 'detection', 'prediction', prediction.id)
    outcome['points_awarded'] = POINTS_CONFIDENT_DETECTION
    outcome['reason'] = 'Confident detection of a new image.'
    return _after_confident(user_id, outcome)


def _after_confident(user_id, outcome):
    """Badges/challenges reflect every confident detection, even ones that earned no points."""
    for b in check_and_award_badges(user_id):
        meta = b.to_dict()
        notify(user_id, 'achievement', f"New badge: {meta['name']}", meta['description'], '/dashboard/rewards')
        outcome['new_badges'].append(meta)
    try:
        challenge_status = get_challenges_status(user_id)
        for kind in challenge_status.get('newly_completed', []):
            info = challenge_status[kind]
            notify(user_id, 'challenge', f"{kind.title()} challenge complete!",
                   f"{info['title']} (+{info['bonus']} points)", '/dashboard/rewards')
    except Exception:
        pass
    return outcome


def build_summary(user_id):
    _after_confident(user_id, {'new_badges': []})  # backfill badges already earned by existing detections
    balance = get_balance(user_id)
    points_30d = get_points_since(user_id, datetime.utcnow() - timedelta(days=30))
    current_streak, best_streak = compute_streaks(user_id)
    from app.models.rewards import UserBadge
    badges = [b.to_dict() for b in UserBadge.query.filter_by(user_id=user_id).order_by(UserBadge.earned_at.desc()).all()]
    return {
        'points': balance,
        'points_30d': points_30d,
        'streak_days': current_streak,
        'best_streak': best_streak,
        'badges': badges,
        'next_badges': next_badge_progress(user_id),
        'recent': [e.to_dict() for e in recent_entries(user_id, 10)]
    }


def get_rules():
    return RULES


def already_took_quiz_today(user_id):
    from app.models.quiz import QuizAttempt
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    return QuizAttempt.query.filter(
        QuizAttempt.user_id == user_id, QuizAttempt.completed_at >= today_start).first() is not None


def submit_quiz(user_id, answers):
    """Score answers server-side against QuizQuestion.correct_index, store the
    attempt, and award points (score * POINTS_PER_QUIZ_PERCENT), once per day."""
    from app.models.quiz import QuizQuestion, QuizAttempt
    first_today = not already_took_quiz_today(user_id)
    # Score against the full served question set so skipping questions can't fake 100%.
    questions = QuizQuestion.query.order_by(QuizQuestion.id).limit(10).all()
    if not questions:
        return {'error': 'No quiz questions available.'}, None
    try:
        chosen = {int(k): int(v) for k, v in answers.items()}
    except (TypeError, ValueError):
        return {'error': 'Answers must map question id to option index.'}, None
    score = sum(1 for q in questions if chosen.get(q.id) == q.correct_index)
    attempt = QuizAttempt(user_id=user_id, score=score, total_questions=len(questions), answers=answers)
    db.session.add(attempt)
    db.session.commit()

    from app.services.rewards_rules import POINTS_PER_QUIZ_PERCENT
    points = score * POINTS_PER_QUIZ_PERCENT if first_today else 0
    if first_today:
        award_points(user_id, points, 'quiz', 'quiz_attempt', attempt.id)

    new_badges = check_and_award_badges(user_id)
    for b in new_badges:
        meta = b.to_dict()
        notify(user_id, 'achievement', f"New badge: {meta['name']}", meta['description'], '/dashboard/rewards')

    return None, {'attempt': attempt.to_dict(), 'points_awarded': points,
                  'points_note': None if first_today else 'Quiz points are awarded once per day; this practice attempt earned 0.',
                  'review': [{'id': q.id, 'chosen': chosen.get(q.id), **q.to_dict(include_answer=True)} for q in questions],
                  'new_badges': [b.to_dict() for b in new_badges]}
