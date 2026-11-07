"""Self-service account deletion (privacy control). Requires the current password."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.user import User
from app.utils.helpers import success_response, error_response
from app.services.account_deletion import delete_user

blueprint = Blueprint('account', __name__)
URL_PREFIX = '/api/auth/account'


@blueprint.route('', methods=['DELETE'])
@jwt_required()
def delete_my_account():
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return error_response('Account not found', 404)
    data = request.get_json(silent=True) or {}
    if not user.check_password(data.get('password') or ''):
        return error_response('Password is incorrect', 400)
    if user.role == 'admin' and User.query.filter_by(role='admin').count() == 1:
        return error_response('The last admin account cannot be deleted', 400)
    delete_user(user.id)
    return success_response('Your account and all its data have been deleted')
