"""Opt-in leaderboard, keyed by points over a period. Never exposes email."""
from datetime import datetime, timedelta
from app import db
from app.models.rewards import PointsLedger
from app.models.preference import UserPreference
from app.models.user import User, UserProfile


def _display_name(user):
    full_name = user.profile.full_name if user.profile else None
    if not full_name:
        return f'EcoVision user #{user.id}'
    parts = full_name.strip().split()
    if len(parts) == 1:
        return parts[0]
    return f'{parts[0]} {parts[-1][0].upper()}.'


def get_leaderboard(period='30d', limit=20):
    opted_in_ids = {p.user_id for p in UserPreference.query.filter_by(leaderboard_opt_in=True).all()}
    if not opted_in_ids:
        return []

    query = db.session.query(PointsLedger.user_id, db.func.sum(PointsLedger.points).label('total')) \
        .filter(PointsLedger.user_id.in_(opted_in_ids))
    if period == '30d':
        since = datetime.utcnow() - timedelta(days=30)
        query = query.filter(PointsLedger.created_at >= since)
    rows = query.group_by(PointsLedger.user_id).order_by(db.desc('total')).limit(limit).all()

    out = []
    for rank, (user_id, total) in enumerate(rows, start=1):
        user = User.query.get(user_id)
        if not user:
            continue
        out.append({'rank': rank, 'display_name': _display_name(user), 'points': int(total)})
    return out
