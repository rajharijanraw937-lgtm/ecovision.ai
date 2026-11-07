"""Forgot password without email: a user's request reaches the Admin Console; an admin issues a one-time temporary password.

Administrators reset their own password on the server: `flask reset-admin-password <email>` (no public web flow).
"""
import secrets
from flask import Blueprint, request
from app import db, limiter
from app.models.user import User
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response, log_activity
from app.utils.validators import validate_email

blueprint = Blueprint('password_reset', __name__)
URL_PREFIX = '/api/password-reset'
GENERIC = 'If this email belongs to a user account, the administrator has been notified and will contact you with a temporary password.'


@blueprint.route('/request', methods=['POST'])
@limiter.limit('5 per hour')
def request_reset():
    email = ((request.get_json(silent=True) or {}).get('email') or '').strip().lower()
    if not validate_email(email):
        return error_response('Enter a valid email address', 422)
    user = User.query.filter_by(email=email, role='user', is_active=True).first()
    if user:  # same answer either way, so the form cannot be used to discover which emails are registered
        from app.services.notification_service import notify_admins
        notify_admins('Password reset requested', email, f'/admin/users?q={email}')
        log_activity(user.id, 'password_reset_requested')
    return success_response(GENERIC)


@blueprint.route('/admin/<int:uid>', methods=['POST'])
@admin_required
def issue_temporary_password(admin, uid):
    user = User.query.get_or_404(uid)
    if user.role == 'admin':
        return error_response('Administrator passwords are reset on the server (flask reset-admin-password)', 403)
    temp = secrets.token_urlsafe(9)  # ~12 chars; shown to the admin once, never stored in plain text
    user.set_password(temp)
    db.session.commit()
    log_activity(admin.id, 'admin_issue_temp_password', 'user', uid)
    return success_response('Temporary password created. Give it to the user privately; they should change it in Profile & Settings.',
                            {'temporary_password': temp})
