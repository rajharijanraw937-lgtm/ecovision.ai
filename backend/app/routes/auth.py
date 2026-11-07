from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db, limiter
from app.utils import rate_limits as rl
from app.models.user import User, UserProfile
from app.utils.validators import validate_registration
from app.utils.helpers import log_activity, error_response, success_response
import secrets

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@limiter.limit(rl.REGISTER)
def register():
    data = request.get_json()
    if not data:
        return error_response('No data provided')
    errors = validate_registration(data)
    if errors:
        return error_response('Validation failed', 422, errors)
    if User.query.filter_by(email=data['email'].lower()).first():
        return error_response('Email already registered', 409)
    user = User(email=data['email'].lower())
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()
    profile = UserProfile(
        user_id=user.id,
        full_name=data['full_name'].strip(),
        phone=data.get('phone', ''),
        city=data.get('city', '')
    )
    db.session.add(profile)
    db.session.commit()
    log_activity(user.id, 'register')
    from app.services.notification_service import notify_admins
    notify_admins('New user registered', f"{profile.full_name} ({profile.city or 'no city'})", '/admin/users')
    token = create_access_token(identity=str(user.id))
    return success_response('Registration successful', {'token': token, 'user': user.to_dict()}, 201)

@auth_bp.route('/login', methods=['POST'])
@limiter.limit(rl.LOGIN, key_func=rl.login_key)
def login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return error_response('Email and password are required')
    user = User.query.filter_by(email=data['email'].lower()).first()
    if not user or not user.check_password(data['password']):
        return error_response('Invalid email or password', 401)
    if not user.is_active:
        return error_response('Account is deactivated. Contact support.', 403)
    portal = data.get('portal')  # separate sign-in pages: 'user' (/login) and 'admin' (/admin/login)
    if portal == 'admin' and user.role != 'admin':
        log_activity(user.id, 'admin_login_denied')
        return error_response('This sign-in is for administrators only. Go back and choose User Login.', 403)
    if portal == 'user' and user.role == 'admin':
        return error_response('Administrator accounts cannot sign in here. Go back and choose Admin Login.', 403)
    token = create_access_token(identity=str(user.id))
    log_activity(user.id, 'login')
    return success_response('Login successful', {'token': token, 'user': user.to_dict()})

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    return success_response('Profile retrieved', user.to_dict())

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    if not data:
        return error_response('No data provided')
    profile = user.profile
    if not profile:
        profile = UserProfile(user_id=user_id)
        db.session.add(profile)
    if 'full_name' in data:
        profile.full_name = data['full_name'].strip()
    if 'phone' in data:
        profile.phone = data['phone']
    if 'city' in data:
        profile.city = data['city']
    db.session.commit()
    return success_response('Profile updated', user.to_dict())

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    from app.utils.validators import validate_password
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    if not user.check_password(data.get('current_password', '')):
        return error_response('Current password is incorrect', 400)
    valid, msg = validate_password(data.get('new_password', ''))
    if not valid:
        return error_response(msg)
    if data.get('new_password') != data.get('confirm_password'):
        return error_response('New passwords do not match')
    user.set_password(data['new_password'])
    db.session.commit()
    return success_response('Password changed successfully')
