"""Series/aggregation helpers for the admin Analytics & Reports feature — everything derived from real DB rows."""
from app.utils.timefmt import local, utc
from collections import defaultdict
from app.models.user import User
from app.models.prediction import Prediction
from app.models.environmental import EnvironmentalRecord
from app.services.analytics_range import bucket_keys, bucket_start, bucket_label
from app.services.analytics_range import parse_range, parse_granularity  # noqa: F401 re-exported for routes

__all__ = ['parse_range', 'parse_granularity', 'build_series', 'totals_from_series',
           'top_categories', 'sources', 'active_users']


def _weight_rows(start, end):
    """All (material, kg, timestamp) across every user, mirroring insights_impact._weight_rows but platform-wide."""
    rq = EnvironmentalRecord.query.filter(EnvironmentalRecord.recorded_at >= utc(start), EnvironmentalRecord.recorded_at < utc(end))
    pq = Prediction.query.filter(Prediction.weight_kg > 0, Prediction.is_confident.is_(True),
                                  Prediction.created_at >= utc(start), Prediction.created_at < utc(end))
    for r in rq.all():
        yield r.category, r.weight_kg or 0, r.recorded_at
    for p in pq.all():
        yield p.predicted_category, p.weight_kg or 0, p.created_at


def build_series(start, end, granularity):
    keys = bucket_keys(start, end, granularity)
    buckets = {k: {'predictions': 0, 'uncertain': 0, 'signups': 0, 'recycled_kg': 0.0} for k in keys}

    def _find(dt):
        return bucket_start(local(dt), granularity)

    for p in Prediction.query.filter(Prediction.created_at >= utc(start), Prediction.created_at < utc(end)).all():
        b = buckets.get(_find(p.created_at))
        if b is None:
            continue
        b['predictions'] += 1
        if not p.is_confident:
            b['uncertain'] += 1

    for u in User.query.filter(User.created_at >= utc(start), User.created_at < utc(end)).all():
        b = buckets.get(_find(u.created_at))
        if b is not None:
            b['signups'] += 1

    for _mat, kg, ts in _weight_rows(start, end):
        b = buckets.get(_find(ts))
        if b is not None:
            b['recycled_kg'] += kg

    series = []
    for k in keys:
        b = buckets[k]
        series.append({'period': bucket_label(k, granularity), 'predictions': b['predictions'], 'uncertain': b['uncertain'],
                        'signups': b['signups'], 'recycled_kg': round(b['recycled_kg'], 3)})
    return series


def totals_from_series(series):
    predictions = sum(s['predictions'] for s in series)
    uncertain = sum(s['uncertain'] for s in series)
    signups = sum(s['signups'] for s in series)
    recycled_kg = round(sum(s['recycled_kg'] for s in series), 3)
    uncertain_rate = round(100 * uncertain / predictions, 1) if predictions else 0
    return {'predictions': predictions, 'uncertain': uncertain, 'signups': signups,
            'recycled_kg': recycled_kg, 'uncertain_rate': uncertain_rate}


def top_categories(start, end, limit=10):
    counts = defaultdict(int)
    q = Prediction.query.filter(Prediction.created_at >= utc(start), Prediction.created_at < utc(end), Prediction.is_confident.is_(True))
    for p in q.all():
        counts[p.predicted_category] += 1
    ordered = sorted(counts.items(), key=lambda kv: -kv[1])[:limit]
    return [{'category': c, 'count': n} for c, n in ordered]


def sources(start, end):
    counts = defaultdict(int)
    for p in Prediction.query.filter(Prediction.created_at >= utc(start), Prediction.created_at < utc(end)).all():
        counts[p.source or 'upload'] += 1
    return [{'source': s, 'count': n} for s, n in counts.items()]


def active_users(start, end):
    rows = Prediction.query.filter(Prediction.created_at >= utc(start), Prediction.created_at < utc(end)).with_entities(Prediction.user_id).distinct().all()
    return len(rows)
