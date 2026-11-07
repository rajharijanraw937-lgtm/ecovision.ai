"""Admin review queue for recycling centres: list (incl. pending user suggestions), verify, reject."""
from datetime import datetime
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.recycling_centre import RecyclingCentre
from app.utils.helpers import success_response, error_response, paginate_query, log_activity

blueprint = Blueprint('admin_centres', __name__)
URL_PREFIX = '/api/admin/centres-review'


def _admin():
    u = User.query.get(int(get_jwt_identity()))
    return u if u and u.role == 'admin' else None


def _suggester(c):
    src = c.data_source or ''
    return int(src.split(':', 1)[1]) if src.startswith('user_suggestion:') and src.split(':', 1)[1].isdigit() else None


def _notify(user_id, title, body):
    if not user_id:
        return
    try:
        from app.services.notification_service import notify
        notify(user_id, 'info', title, body, '/dashboard/centres')
    except Exception:
        pass


@blueprint.route('', methods=['GET'])
@jwt_required()
def list_centres():
    if not _admin():
        return error_response('Admin access required', 403)
    status = request.args.get('status', 'all')
    q = RecyclingCentre.query.order_by(RecyclingCentre.created_at.desc())
    if status == 'pending':
        q = q.filter_by(is_verified=False)
    elif status == 'verified':
        q = q.filter_by(is_verified=True)
    page = paginate_query(q, request.args.get('page', 1, type=int), 50)
    page['items'] = [{**c.to_dict(), 'suggested_by': _suggester(c)} for c in page['items']]
    page['pending_count'] = RecyclingCentre.query.filter_by(is_verified=False).count()
    return success_response('Centres', page)


@blueprint.route('/<int:centre_id>/verify', methods=['POST'])
@jwt_required()
def verify(centre_id):
    admin = _admin()
    if not admin:
        return error_response('Admin access required', 403)
    c = RecyclingCentre.query.get_or_404(centre_id)
    c.is_verified = True
    c.verification_date = datetime.utcnow()
    c.last_updated = datetime.utcnow()
    db.session.commit()
    log_activity(admin.id, 'verify_centre', 'recycling_centre', c.id)
    _notify(_suggester(c), f'Your suggested place "{c.name}" is now on the map', 'Thank you for helping others recycle.')
    return success_response('Centre verified and now public', c.to_dict())


@blueprint.route('/<int:centre_id>/reject', methods=['POST'])
@jwt_required()
def reject(centre_id):
    admin = _admin()
    if not admin:
        return error_response('Admin access required', 403)
    c = RecyclingCentre.query.get_or_404(centre_id)
    if c.is_verified:
        return error_response('Verified centres must be deleted from Recycling Centres, not rejected', 400)
    reason = ((request.get_json(silent=True) or {}).get('reason') or 'Could not be verified').strip()[:200]
    suggester, name = _suggester(c), c.name
    db.session.delete(c)
    db.session.commit()
    log_activity(admin.id, 'reject_centre', 'recycling_centre', centre_id, {'reason': reason})
    _notify(suggester, f'Your suggested place "{name}" was not added', reason)
    return success_response('Suggestion rejected')
