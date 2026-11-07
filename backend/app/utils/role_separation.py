"""Keep the two portals apart on the server: administrator accounts may not use user-only APIs
(admin-only APIs already require the admin role via admin_auth.admin_required)."""
from flask import request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.utils.helpers import error_response

USER_ONLY_PREFIXES = ('/api/predict', '/api/history', '/api/insights', '/api/environmental', '/api/rewards',
                      '/api/community', '/api/feedback', '/api/goals', '/api/my-report')
ADMIN_ALLOWED = ('/api/feedback/admin',)
ADMIN_READ_ONLY = ('/api/community/challenges',)  # Community Moderation lists challenges (admins create/delete via /api/admin)


def deny_admin_on_user_apis():
    path = request.path
    if request.method == 'OPTIONS' or not path.startswith(USER_ONLY_PREFIXES) or path.startswith(ADMIN_ALLOWED):
        return None
    if request.method == 'GET' and path.startswith(ADMIN_READ_ONLY):
        return None
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
    except Exception:
        return None  # invalid/expired tokens are answered by the route's own @jwt_required (401)
    if identity is None:
        return None
    from app.models.user import User
    user = User.query.get(int(identity))
    if user and user.role == 'admin':
        return error_response('Administrator accounts use the Admin Console, not the user app.', 403)
    return None


def init_app(app):
    app.before_request(deny_admin_on_user_apis)
