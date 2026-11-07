from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.prediction import Prediction
from app.utils.helpers import success_response
from sqlalchemy import func
from app import db
from datetime import datetime, timedelta

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard():
    user_id = int(get_jwt_identity())
    total = Prediction.query.filter_by(user_id=user_id).count()
    by_category = db.session.query(
        Prediction.predicted_category, func.count(Prediction.id)
    ).filter_by(user_id=user_id).group_by(Prediction.predicted_category).all()
    return success_response('Dashboard data', {
        'total_predictions': total,
        'by_category': [{'category': c, 'count': n} for c, n in by_category]
    })

@analytics_bp.route('/trends', methods=['GET'])
@jwt_required()
def trends():
    user_id = int(get_jwt_identity())
    days = request.args.get('days', 30, type=int)
    since = datetime.utcnow() - timedelta(days=days)
    daily = db.session.query(
        func.date(Prediction.created_at).label('date'),
        func.count(Prediction.id).label('count')
    ).filter(
        Prediction.user_id == user_id,
        Prediction.created_at >= since
    ).group_by(func.date(Prediction.created_at)).order_by('date').all()
    return success_response('Trend data', [{'date': str(d.date), 'count': d.count} for d in daily])
