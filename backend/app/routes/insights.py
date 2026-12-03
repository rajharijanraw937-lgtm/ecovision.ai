"""Dashboard + profile statistics, analytics with date filters — all computed from the user's own data."""
from app.utils.timefmt import local_now
from datetime import datetime, timedelta
from app.services.quick_tips import get_quick_tip
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.user import User
from app.utils.helpers import success_response, error_response
from app.services import insights_stats as st
from app.services import insights_impact as ii
from app.services.tips_data import get_tip_for_date
from app.services.history_status import recycling_status

blueprint = Blueprint('insights', __name__)
URL_PREFIX = '/api/insights'


def _uid():
    return int(get_jwt_identity())


@blueprint.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard():
    uid = _uid()
    rows = st.predictions(uid)
    recent = sorted(rows, key=lambda p: p.created_at, reverse=True)[:5]
    return success_response('Dashboard', {
        **st.summary(rows),
        'impact': ii.impact(uid),
        'weekly': st.weekly(rows),
        'monthly': st.monthly(rows),
        'recent': [{**p.to_dict(), 'status': recycling_status(p.predicted_category if p.is_confident else 'uncertain')} for p in recent],
        'tip': get_tip_for_date(local_now().date()),
        'latest_tip': get_quick_tip(recent[0].predicted_category) if recent and recent[0].is_confident else None,
    })


@blueprint.route('/analytics', methods=['GET'])
@jwt_required()
def analytics():
    """?from=YYYY-MM-DD&to=YYYY-MM-DD (inclusive). Defaults to the last 30 days."""
    try:
        end = datetime.fromisoformat(request.args['to']) + timedelta(days=1) if request.args.get('to') else local_now() + timedelta(days=1)
        start = datetime.fromisoformat(request.args['from']) if request.args.get('from') else end - timedelta(days=31)
    except ValueError:
        return error_response('Dates must be YYYY-MM-DD', 422)
    if start >= end or (end - start).days > 400:
        return error_response('Date range must be valid and at most 400 days', 422)
    start = datetime(start.year, start.month, start.day)
    end = datetime(end.year, end.month, end.day)
    uid = _uid()
    rows = st.predictions(uid, start, end)
    all_rows = st.predictions(uid)
    return success_response('Analytics', {
        'range': {'from': start.date().isoformat(), 'to': (end - timedelta(days=1)).date().isoformat()},
        **st.summary(rows),
        'daily': st.daily(rows, start, end),
        'weekly': st.weekly(all_rows),
        'monthly': st.monthly(all_rows),
        **st.activity(rows),
        'impact': ii.impact(uid, start, end),
    })


@blueprint.route('/profile-stats', methods=['GET'])
@jwt_required()
def profile_stats():
    uid = _uid()
    user = User.query.get(uid)
    rows = st.predictions(uid)
    s = st.summary(rows)
    return success_response('Profile stats', {
        'detections': s['total'], 'confident': s['confident'],
        'categories': len([c for c in s['by_category'] if c['category'] != 'uncertain']),
        'recycled_kg': ii.impact(uid)['total_kg'], 'member_since': user.created_at.isoformat(),
    })
