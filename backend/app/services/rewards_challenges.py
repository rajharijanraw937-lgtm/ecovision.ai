"""Daily/weekly challenges computed from real prediction data, with idempotent bonus awards."""
from datetime import datetime, timedelta
from app.models.prediction import Prediction
from app.models.rewards import ChallengeCompletion
from app.services.rewards_ledger import award_points
from app.services.rewards_rules import DAILY_CHALLENGE_BONUS, WEEKLY_CHALLENGE_BONUS
from app.services.rewards_streak import compute_streaks

CATEGORIES = ['plastic', 'paper', 'metal', 'glass', 'cardboard', 'organic', 'textile']


def _day_key(dt=None):
    return (dt or datetime.utcnow()).strftime('%Y-%m-%d')


def _week_key(dt=None):
    dt = dt or datetime.utcnow()
    y, w, _ = dt.isocalendar()
    return f'{y}-W{w:02d}'


def _daily_challenge_def(day_key):
    """Deterministic daily challenge rotating by date."""
    idx = int(day_key.replace('-', '')) % 2
    if idx == 0:
        return {'code': 'daily_recyclable_3', 'title': 'Detect 3 recyclable items today', 'target': 3,
                'check': lambda preds: sum(1 for p in preds if p.is_confident and p.predicted_category != 'trash')}
    category = CATEGORIES[int(day_key.replace('-', '')) % len(CATEGORIES)]
    return {'code': f'daily_category_{category}', 'title': f'Detect a {category} item today', 'target': 1,
            'check': lambda preds: sum(1 for p in preds if p.is_confident and p.predicted_category == category)}


def _weekly_challenge_def(week_key):
    idx = int(week_key.split('-W')[1]) % 2
    if idx == 0:
        return {'code': 'weekly_4_categories', 'title': 'Detect items in 4 different categories this week', 'target': 4,
                'check': lambda preds: len({p.predicted_category for p in preds if p.is_confident})}
    return {'code': 'weekly_5_streak', 'title': 'Keep a 5-day streak', 'target': 5,
            'check': lambda preds, user_id=None: compute_streaks(user_id)[0]}


def _day_start():
    return datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)


def _week_start():
    now = datetime.utcnow()
    return (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)


def _maybe_award(user_id, challenge_code, period_key, bonus):
    if ChallengeCompletion.query.filter_by(
            user_id=user_id, challenge_code=challenge_code, period_key=period_key).first():
        return False
    from app import db
    db.session.add(ChallengeCompletion(user_id=user_id, challenge_code=challenge_code, period_key=period_key))
    db.session.commit()
    award_points(user_id, bonus, 'challenge', reference_type='challenge', reference_id=None)
    return True


def get_challenges_status(user_id):
    """Return current daily & weekly challenge status, awarding bonuses on completion."""
    day_key, week_key = _day_key(), _week_key()
    daily = _daily_challenge_def(day_key)
    weekly = _weekly_challenge_def(week_key)

    daily_preds = Prediction.query.filter(Prediction.user_id == user_id, Prediction.created_at >= _day_start()).all()
    weekly_preds = Prediction.query.filter(Prediction.user_id == user_id, Prediction.created_at >= _week_start()).all()

    daily_progress = daily['check'](daily_preds)
    try:
        weekly_progress = weekly['check'](weekly_preds)
    except TypeError:
        weekly_progress = weekly['check'](weekly_preds, user_id)

    daily_done = daily_progress >= daily['target']
    weekly_done = weekly_progress >= weekly['target']
    daily_awarded = _maybe_award(user_id, daily['code'], day_key, DAILY_CHALLENGE_BONUS) if daily_done else False
    weekly_awarded = _maybe_award(user_id, weekly['code'], week_key, WEEKLY_CHALLENGE_BONUS) if weekly_done else False

    already_daily = ChallengeCompletion.query.filter_by(user_id=user_id, challenge_code=daily['code'], period_key=day_key).first() is not None
    already_weekly = ChallengeCompletion.query.filter_by(user_id=user_id, challenge_code=weekly['code'], period_key=week_key).first() is not None

    return {
        'daily': {'title': daily['title'], 'progress': min(daily_progress, daily['target']), 'target': daily['target'],
                  'completed': already_daily, 'bonus': DAILY_CHALLENGE_BONUS},
        'weekly': {'title': weekly['title'], 'progress': min(weekly_progress, weekly['target']), 'target': weekly['target'],
                   'completed': already_weekly, 'bonus': WEEKLY_CHALLENGE_BONUS},
        'newly_completed': [c for c, done in (('daily', daily_awarded), ('weekly', weekly_awarded)) if done]
    }
