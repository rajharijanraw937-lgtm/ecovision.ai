"""Admin user management: filtered list with stats, detail, full edit (profile, email, role, status)."""
from flask import Blueprint, request
from sqlalchemy import or_, func
from app import db
from app.models.user import User, UserProfile
from app.models.prediction import Prediction
from app.models.community import Post
from app.models.rewards import PointsLedger
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, paginate_query, log_activity
from app.utils.validators import validate_email, validate_phone

blueprint = Blueprint('admin_users', __name__)
URL_PREFIX = '/api/admin/users-manage'


def _stats(uid):
    return {
        'predictions': Prediction.query.filter_by(user_id=uid).count(),
        'posts': Post.query.filter_by(user_id=uid).count(),
        'points': int(db.session.query(func.coalesce(func.sum(PointsLedger.points), 0)).filter(PointsLedger.user_id == uid).scalar()),
        'last_prediction': (lambda p: p.created_at.isoformat() if p else None)(Prediction.query.filter_by(user_id=uid).order_by(Prediction.created_at.desc()).first()),
    }


@blueprint.route('', methods=['GET'])
@admin_required
def list_users(admin):
    q = User.query.outerjoin(UserProfile)
    term = (request.args.get('q') or '').strip()
    if term:
        like = f'%{term}%'
        q = q.filter(or_(User.email.ilike(like), UserProfile.full_name.ilike(like), UserProfile.city.ilike(like), UserProfile.phone.ilike(like)))
    if request.args.get('role') in ('user', 'admin'):
        q = q.filter(User.role == request.args['role'])
    if request.args.get('status') in ('active', 'inactive'):
        q = q.filter(User.is_active.is_(request.args['status'] == 'active'))
    q = q.order_by(User.created_at.desc())
    page = paginate_query(q, request.args.get('page', 1, type=int), 25)
    page['items'] = [{**u.to_dict(), 'stats': _stats(u.id)} for u in page['items']]
    return success_response('Users', page)


@blueprint.route('/<int:uid>', methods=['GET'])
@admin_required
def detail(admin, uid):
    u = User.query.get_or_404(uid)
    recent = Prediction.query.filter_by(user_id=uid).order_by(Prediction.created_at.desc()).limit(10).all()
    return success_response('User', {**u.to_dict(), 'stats': _stats(uid), 'recent_predictions': [p.to_dict() for p in recent]})


@blueprint.route('/<int:uid>', methods=['PUT'])
@admin_required
def edit(admin, uid):
    u = User.query.get_or_404(uid)
    d = request.get_json() or {}
    if uid == admin.id and (d.get('role') == 'user' or d.get('is_active') is False):
        return error_response('You cannot remove your own admin rights or deactivate yourself', 400)
    if 'email' in d:
        email = (d['email'] or '').strip().lower()
        if not validate_email(email):
            return error_response('Invalid email address', 422)
        if User.query.filter(User.email == email, User.id != uid).first():
            return error_response('Another account already uses this email', 409)
        u.email = email
    if 'phone' in d and d['phone'] and not validate_phone(d['phone']):
        return error_response('Invalid phone number', 422)
    if d.get('role') in ('user', 'admin'):
        u.role = d['role']
    if 'is_active' in d:
        u.is_active = bool(d['is_active'])
    profile = u.profile or UserProfile(user_id=uid, full_name=u.email.split('@')[0])
    for field in ('full_name', 'phone', 'city'):
        if field in d:
            setattr(profile, field, (d[field] or '').strip()[:100] or None)
    if not profile.full_name:
        return error_response('Full name is required', 422)
    db.session.add(profile)
    db.session.commit()
    log_activity(admin.id, 'admin_edit_user', 'user', uid, {k: v for k, v in d.items() if k != 'password'})
    return success_response('User updated', {**u.to_dict(), 'stats': _stats(uid)})
