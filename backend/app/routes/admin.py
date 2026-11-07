from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User, UserProfile
from app.models.prediction import Prediction
from app.models.recycling_centre import RecyclingCentre, CentreMaterial
from app.models.activity_log import ActivityLog
from app.models.environmental import ModelVersion
from app.utils.helpers import success_response, error_response, paginate_query

admin_bp = Blueprint('admin', __name__)

def require_admin():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role != 'admin':
        return None, (error_response('Admin access required', 403))
    return user, None

@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def admin_dashboard():
    _, err = require_admin()
    if err: return err
    return success_response('Admin dashboard', {
        'total_users': User.query.count(),
        'total_predictions': Prediction.query.count(),
        'total_centres': RecyclingCentre.query.count(),
        'recent_predictions': [p.to_dict() for p in Prediction.query.order_by(Prediction.created_at.desc()).limit(10)]
    })

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def list_users():
    _, err = require_admin()
    if err: return err
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    query = User.query
    if search:
        query = query.filter(User.email.ilike(f'%{search}%'))
    result = paginate_query(query, page)
    result['items'] = [u.to_dict() for u in result['items']]
    return success_response('Users retrieved', result)

@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    _, err = require_admin()
    if err: return err
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    if 'is_active' in data:
        user.is_active = data['is_active']
    if 'role' in data and data['role'] in ('user', 'admin'):
        user.role = data['role']
    db.session.commit()
    return success_response('User updated', user.to_dict())

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    admin, err = require_admin()
    if err: return err
    if admin.id == user_id:
        return error_response('You cannot delete your own admin account', 400)
    User.query.get_or_404(user_id)
    from app.services.account_deletion import delete_user as purge_user
    purge_user(user_id)
    return success_response('User deleted')

@admin_bp.route('/centres', methods=['POST'])
@jwt_required()
def add_centre():
    _, err = require_admin()
    if err: return err
    data = request.get_json()
    centre = RecyclingCentre(
        name=data['name'], address=data.get('address'), city=data.get('city'),
        latitude=data.get('latitude'), longitude=data.get('longitude'),
        phone=data.get('phone'), website=data.get('website'),
        opening_hours=data.get('opening_hours'), is_verified=data.get('is_verified', False),
        data_source=data.get('data_source', 'admin_entry')
    )
    db.session.add(centre)
    db.session.flush()
    for mat in data.get('materials', []):
        db.session.add(CentreMaterial(centre_id=centre.id, material_name=mat))
    db.session.commit()
    return success_response('Centre added', centre.to_dict(), 201)

@admin_bp.route('/centres/<int:centre_id>', methods=['PUT'])
@jwt_required()
def update_centre(centre_id):
    _, err = require_admin()
    if err: return err
    centre = RecyclingCentre.query.get_or_404(centre_id)
    data = request.get_json()
    for field in ('name', 'address', 'city', 'latitude', 'longitude', 'phone', 'website', 'opening_hours', 'is_verified', 'data_source'):
        if field in data:
            setattr(centre, field, data[field])
    if 'materials' in data:
        CentreMaterial.query.filter_by(centre_id=centre_id).delete()
        for mat in data['materials']:
            db.session.add(CentreMaterial(centre_id=centre_id, material_name=mat))
    db.session.commit()
    return success_response('Centre updated', centre.to_dict())

@admin_bp.route('/centres/<int:centre_id>', methods=['DELETE'])
@jwt_required()
def delete_centre(centre_id):
    _, err = require_admin()
    if err: return err
    centre = RecyclingCentre.query.get_or_404(centre_id)
    db.session.delete(centre)
    db.session.commit()
    return success_response('Centre deleted')

@admin_bp.route('/predictions', methods=['GET'])
@jwt_required()
def list_predictions():
    _, err = require_admin()
    if err: return err
    page = request.args.get('page', 1, type=int)
    result = paginate_query(Prediction.query.order_by(Prediction.created_at.desc()), page)
    result['items'] = [p.to_dict() for p in result['items']]
    return success_response('Predictions retrieved', result)

@admin_bp.route('/logs', methods=['GET'])
@jwt_required()
def activity_logs():
    _, err = require_admin()
    if err: return err
    page = request.args.get('page', 1, type=int)
    result = paginate_query(ActivityLog.query.order_by(ActivityLog.created_at.desc()), page)
    result['items'] = [l.to_dict() for l in result['items']]
    return success_response('Logs retrieved', result)
