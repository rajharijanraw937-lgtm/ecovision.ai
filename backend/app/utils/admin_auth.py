"""`@admin_required` — JWT + role check in one decorator; the admin User is passed as the first argument."""
from functools import wraps
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.user import User
from app.utils.helpers import error_response


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user = User.query.get(int(get_jwt_identity()))
        if not user or user.role != 'admin' or not user.is_active:
            return error_response('Admin access required', 403)
        return fn(user, *args, **kwargs)
    return wrapper
