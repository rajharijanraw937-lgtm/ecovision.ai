"""Activity logs (user / admin / system errors) with filters, plus app-wide capture of unexpected server errors."""
import traceback
from flask import Blueprint, request, jsonify
from sqlalchemy import or_
from werkzeug.exceptions import HTTPException
from app import db
from app.models.activity_log import ActivityLog
from app.models.user import User
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, paginate_query

blueprint = Blueprint('admin_logs', __name__)
URL_PREFIX = '/api/admin/logs-manage'


@blueprint.app_errorhandler(Exception)
def capture_unexpected(err):
    """Record unhandled exceptions as 'system_error' logs and return a clean JSON 500 instead of an HTML page."""
    if isinstance(err, HTTPException):
        return err
    db.session.rollback()
    try:
        db.session.add(ActivityLog(action='system_error', resource_type=request.path[:50], ip_address=request.remote_addr,
                                   details={'method': request.method, 'path': request.path, 'error': repr(err)[:300],
                                            'trace': traceback.format_exc()[-1500:]}))
        db.session.commit()
    except Exception:
        db.session.rollback()
    return jsonify({'success': False, 'message': 'Something went wrong on the server. The error has been logged.'}), 500


@blueprint.route('', methods=['GET'])
@admin_required
def list_logs(admin):
    a = request.args
    q = ActivityLog.query
    admin_ids = [u.id for u in User.query.filter_by(role='admin').all()]
    kind = a.get('kind')
    if kind == 'error':
        q = q.filter(ActivityLog.action == 'system_error')
    elif kind == 'admin':
        q = q.filter(or_(ActivityLog.action.like('admin_%'), ActivityLog.action.like('moderation_%'), ActivityLog.user_id.in_(admin_ids)), ActivityLog.action != 'system_error')
    elif kind == 'user':
        q = q.filter(~ActivityLog.user_id.in_(admin_ids), ActivityLog.action != 'system_error')
    if a.get('q'):
        q = q.filter(or_(ActivityLog.action.ilike(f"%{a['q']}%"), ActivityLog.resource_type.ilike(f"%{a['q']}%")))
    page = paginate_query(q.order_by(ActivityLog.created_at.desc()), a.get('page', 1, type=int), 50)
    emails = dict(db.session.query(User.id, User.email).filter(User.id.in_({l.user_id for l in page['items'] if l.user_id})).all())
    page['items'] = [{**l.to_dict(), 'user_email': emails.get(l.user_id), 'ip_address': l.ip_address} for l in page['items']]
    return success_response('Logs', page)
