"""Consecutive-day (UTC) detection streak computation, derived from Prediction rows."""
from app.utils.timefmt import local, local_now
from datetime import timedelta
from app.models.prediction import Prediction


def get_confident_detection_dates(user_id):
    """Return a sorted set of distinct UTC dates with >=1 confident detection."""
    rows = Prediction.query.filter_by(user_id=user_id, is_confident=True).all()
    return sorted({local(p.created_at).date() for p in rows})


def compute_streaks(user_id):
    """Return (current_streak, best_streak) in consecutive calendar days."""
    dates = get_confident_detection_dates(user_id)
    if not dates:
        return 0, 0

    best = 1
    run = 1
    for i in range(1, len(dates)):
        if dates[i] == dates[i - 1] + timedelta(days=1):
            run += 1
        elif dates[i] == dates[i - 1]:
            continue
        else:
            run = 1
        best = max(best, run)

    from datetime import datetime
    today = local_now().date()
    last = dates[-1]
    if last != today and last != today - timedelta(days=1):
        current = 0
    else:
        current = 1
        for i in range(len(dates) - 1, 0, -1):
            if dates[i] - dates[i - 1] == timedelta(days=1):
                current += 1
            else:
                break
    return current, best
