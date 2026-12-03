"""Detection statistics computed from the user's Prediction rows (no hardcoded numbers)."""
from app.utils.timefmt import local, utc, local_now
from collections import Counter
from datetime import datetime, timedelta
from app.models.prediction import Prediction
from app.services.impact_factors import classify_category

WEEKDAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']


def predictions(user_id, start=None, end=None):
    q = Prediction.query.filter_by(user_id=user_id)
    if start:
        q = q.filter(Prediction.created_at >= utc(start))
    if end:
        q = q.filter(Prediction.created_at < utc(end))
    return q.order_by(Prediction.created_at.asc()).all()


def _cat(p):
    return p.predicted_category if p.is_confident else 'uncertain'


def summary(rows):
    by_cat = Counter(_cat(p) for p in rows)
    status = Counter(classify_category(_cat(p)) for p in rows)
    total = len(rows)
    pct = lambda n: round(n * 100 / total, 1) if total else 0  # noqa: E731
    return {
        'total': total,
        'confident': sum(1 for p in rows if p.is_confident),
        'by_category': [{'category': c, 'count': n} for c, n in by_cat.most_common()],
        'recyclable': status['recyclable'], 'non_recyclable': status['non_recyclable'], 'special': status['special'],
        'recyclable_pct': pct(status['recyclable']), 'non_recyclable_pct': pct(status['non_recyclable']), 'special_pct': pct(status['special']),
    }


def daily(rows, start, end):
    days = {}
    d = start.date()
    while d < end.date():
        days[d.isoformat()] = 0
        d += timedelta(days=1)
    for p in rows:
        k = local(p.created_at).date().isoformat()
        if k in days:
            days[k] += 1
    return [{'date': k, 'count': v} for k, v in days.items()]


def weekly(rows, weeks=8):
    today = local_now().date()
    monday = today - timedelta(days=today.weekday())
    starts = [monday - timedelta(weeks=i) for i in range(weeks - 1, -1, -1)]
    out = {s.isoformat(): {'week': s.isoformat(), 'total': 0, 'recyclable': 0} for s in starts}
    for p in rows:
        d = local(p.created_at).date()
        key = (d - timedelta(days=d.weekday())).isoformat()
        if key in out:
            out[key]['total'] += 1
            out[key]['recyclable'] += classify_category(_cat(p)) == 'recyclable'
    return list(out.values())


def monthly(rows, months=12):
    now = local_now()
    keys = []
    y, m = now.year, now.month
    for _ in range(months):
        keys.append(f'{y:04d}-{m:02d}')
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    out = {k: {'month': k, 'total': 0, 'recyclable': 0} for k in reversed(keys)}
    for p in rows:
        k = local(p.created_at).strftime('%Y-%m')
        if k in out:
            out[k]['total'] += 1
            out[k]['recyclable'] += classify_category(_cat(p)) == 'recyclable'
    return list(out.values())


def activity(rows):
    wd, hr = Counter(p.created_at.weekday() for p in rows), Counter(p.created_at.hour for p in rows)
    return {'by_weekday': [{'day': WEEKDAYS[i], 'count': wd[i]} for i in range(7)],
            'by_hour': [{'hour': h, 'count': hr[h]} for h in range(24)]}
