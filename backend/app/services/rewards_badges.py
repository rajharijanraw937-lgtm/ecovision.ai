"""Badge definitions and award logic."""
from app import db
from app.models.rewards import UserBadge
from app.models.prediction import Prediction
from app.models.quiz import QuizAttempt
from app.services.rewards_ledger import get_balance
from app.services.rewards_streak import compute_streaks

BADGES = {
    'first_detection': {'name': 'First Detection', 'description': 'Made your first confident detection.', 'icon': 'leaf'},
    'ten_detections': {'name': '10 Detections', 'description': 'Made 10 confident detections.', 'icon': 'leaf'},
    'fifty_detections': {'name': '50 Detections', 'description': 'Made 50 confident detections.', 'icon': 'award'},
    'streak_3': {'name': '3-Day Streak', 'description': 'Detected items for 3 days in a row.', 'icon': 'flame'},
    'streak_7': {'name': '7-Day Streak', 'description': 'Detected items for 7 days in a row.', 'icon': 'flame'},
    'category_explorer': {'name': 'Category Explorer', 'description': 'Detected items from 5+ distinct categories.', 'icon': 'compass'},
    'quiz_master': {'name': 'Quiz Master', 'description': 'Scored 100% on a quiz.', 'icon': 'brain'},
    'eco_contributor': {'name': 'Eco Contributor', 'description': 'Earned 500 total points.', 'icon': 'trophy'},
}


def _detection_count(user_id):
    return Prediction.query.filter_by(user_id=user_id, is_confident=True).count()


def _distinct_categories(user_id):
    rows = db.session.query(Prediction.predicted_category).filter_by(
        user_id=user_id, is_confident=True).distinct().all()
    return {r[0] for r in rows if r[0] and r[0] != 'uncertain'}


def _award_badge(user_id, code):
    if UserBadge.query.filter_by(user_id=user_id, code=code).first():
        return None
    badge = UserBadge(user_id=user_id, code=code)
    db.session.add(badge)
    db.session.commit()
    return badge


def check_and_award_badges(user_id):
    """Evaluate all badge conditions for a user; returns list of newly earned badges."""
    new_badges = []
    count = _detection_count(user_id)
    current_streak, best_streak = compute_streaks(user_id)
    categories = _distinct_categories(user_id)
    balance = get_balance(user_id)
    has_perfect_quiz = QuizAttempt.query.filter_by(user_id=user_id).filter(
        QuizAttempt.score == QuizAttempt.total_questions, QuizAttempt.total_questions > 0).first() is not None

    checks = [
        ('first_detection', count >= 1),
        ('ten_detections', count >= 10),
        ('fifty_detections', count >= 50),
        ('streak_3', best_streak >= 3),
        ('streak_7', best_streak >= 7),
        ('category_explorer', len(categories) >= 5),
        ('quiz_master', has_perfect_quiz),
        ('eco_contributor', balance >= 500),
    ]
    for code, met in checks:
        if met:
            badge = _award_badge(user_id, code)
            if badge:
                new_badges.append(badge)
    return new_badges


def next_badge_progress(user_id):
    """Progress info for badges not yet earned, for the summary endpoint."""
    earned_codes = {b.code for b in UserBadge.query.filter_by(user_id=user_id).all()}
    count = _detection_count(user_id)
    _, best_streak = compute_streaks(user_id)
    categories = len(_distinct_categories(user_id))
    balance = get_balance(user_id)
    progress_map = {
        'first_detection': (count, 1), 'ten_detections': (count, 10), 'fifty_detections': (count, 50),
        'streak_3': (best_streak, 3), 'streak_7': (best_streak, 7),
        'category_explorer': (categories, 5), 'quiz_master': (0, 1), 'eco_contributor': (balance, 500),
    }
    out = []
    for code, meta in BADGES.items():
        if code in earned_codes:
            continue
        progress, target = progress_map.get(code, (0, 1))
        out.append({'code': code, 'name': meta['name'], 'progress': min(progress, target), 'target': target})
    return out
