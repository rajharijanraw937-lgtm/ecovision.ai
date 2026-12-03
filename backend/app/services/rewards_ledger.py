"""Core points-ledger helpers. Balance is always derived, never stored mutably."""
from app.utils.timefmt import utc, local_midnight
from datetime import datetime, timedelta
from app import db
from app.models.rewards import PointsLedger


def award_points(user_id, points, reason_code, reference_type=None, reference_id=None):
    """Insert a ledger entry. `points` may be 0 (recorded for transparency/audit)."""
    entry = PointsLedger(
        user_id=user_id, points=points, reason_code=reason_code,
        reference_type=reference_type, reference_id=reference_id
    )
    db.session.add(entry)
    db.session.commit()
    return entry


def get_balance(user_id):
    total = db.session.query(db.func.coalesce(db.func.sum(PointsLedger.points), 0)) \
        .filter(PointsLedger.user_id == user_id).scalar()
    return int(total or 0)


def get_points_since(user_id, since_dt):
    total = db.session.query(db.func.coalesce(db.func.sum(PointsLedger.points), 0)) \
        .filter(PointsLedger.user_id == user_id, PointsLedger.created_at >= since_dt).scalar()
    return int(total or 0)


def get_points_today(user_id, positive_only_reason=None):
    """Sum of positive detection points awarded today (UTC), used for the daily cap."""
    today_start = utc(local_midnight())
    q = PointsLedger.query.filter(
        PointsLedger.user_id == user_id,
        PointsLedger.created_at >= today_start,
        PointsLedger.points > 0
    )
    if positive_only_reason:
        q = q.filter(PointsLedger.reason_code == positive_only_reason)
    return sum(e.points for e in q.all())


def seconds_since_last_award(user_id):
    last = PointsLedger.query.filter_by(user_id=user_id).order_by(PointsLedger.created_at.desc()).first()
    if not last:
        return None
    return (datetime.utcnow() - last.created_at).total_seconds()


def recent_entries(user_id, limit=10):
    return PointsLedger.query.filter_by(user_id=user_id).order_by(PointsLedger.created_at.desc()).limit(limit).all()
