from app.utils.image_guard import check_saved_image
from app import limiter
from app.utils import rate_limits as rl
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.prediction import Prediction
from app.utils.helpers import save_upload, paginate_query, error_response, success_response, log_activity
from app.services.prediction_service import classify_image

predict_bp = Blueprint('predict', __name__)

@predict_bp.route('/image', methods=['POST'])
@limiter.limit(rl.PREDICT)
@jwt_required()
def predict_image():
    user_id = int(get_jwt_identity())
    if 'image' not in request.files:
        return error_response('No image file provided')
    file = request.files['image']
    if not file.filename:
        return error_response('No file selected')
    from app.utils.validators import allowed_file
    if not allowed_file(file.filename):
        return error_response('Invalid file type. Allowed: jpg, jpeg, png, webp')
    upload_folder = current_app.config['UPLOAD_FOLDER']
    filename, filepath = save_upload(file, upload_folder)
    from app.services.settings_service import get as setting
    bad = check_saved_image(filepath, setting('uploads.max_mb'))
    if bad:
        return error_response(bad, 400)
    result = classify_image(filepath)
    if result.get('error'):
        return error_response(f"Classification unavailable: {result['error']}. The AI model has not been trained/installed yet.", 503)
    prediction = Prediction(
        user_id=user_id,
        image_filename=filename,
        image_path=filepath,
        predicted_category=result['category'],
        confidence=result['confidence'],
        top_predictions=result['top_predictions'],
        is_confident=result['is_confident'],
        source='upload'
    )
    db.session.add(prediction)
    db.session.commit()
    try:
        from app.services import image_store
        image_store.save(prediction.id, filepath)
    except Exception:
        db.session.rollback()  # the photo copy is best-effort; never fail the prediction for it
    log_activity(user_id, 'predict_image', 'prediction', prediction.id)
    reward = None
    try:
        from app.services import rewards_service
        reward = rewards_service.on_prediction(prediction, filepath)
    except Exception:
        reward = None
    return success_response('Image classified', {**prediction.to_dict(), 'recycling_tip': result.get('recycling_tip'), 'reward': reward}, 201)

@predict_bp.route('/frame', methods=['POST'])
@limiter.limit(rl.PREDICT)
@jwt_required()
def predict_frame():
    user_id = int(get_jwt_identity())
    if 'frame' not in request.files:
        return error_response('No frame provided')
    file = request.files['frame']
    upload_folder = current_app.config['UPLOAD_FOLDER']
    filename, filepath = save_upload(file, upload_folder)
    from app.services.settings_service import get as setting
    bad = check_saved_image(filepath, setting('uploads.max_mb'))
    if bad:
        return error_response(bad, 400)
    result = classify_image(filepath)
    if result.get('error'):
        return error_response(f"Classification unavailable: {result['error']}. The AI model has not been trained/installed yet.", 503)
    prediction = Prediction(
        user_id=user_id,
        image_filename=filename,
        image_path=filepath,
        predicted_category=result['category'],
        confidence=result['confidence'],
        top_predictions=result['top_predictions'],
        is_confident=result['is_confident'],
        source='camera'
    )
    db.session.add(prediction)
    db.session.commit()
    try:
        from app.services import image_store
        image_store.save(prediction.id, filepath)
    except Exception:
        db.session.rollback()  # the photo copy is best-effort; never fail the prediction for it
    reward = None
    try:
        from app.services import rewards_service
        reward = rewards_service.on_prediction(prediction, filepath)
    except Exception:
        reward = None
    return success_response('Frame classified', {**prediction.to_dict(), 'recycling_tip': result.get('recycling_tip'), 'reward': reward}, 201)

@predict_bp.route('/', methods=['GET'])
@jwt_required()
def get_predictions():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category')
    query = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.created_at.desc())
    if category:
        query = query.filter_by(predicted_category=category)
    result = paginate_query(query, page)
    result['items'] = [p.to_dict() for p in result['items']]
    return success_response('Predictions retrieved', result)

@predict_bp.route('/<int:prediction_id>', methods=['DELETE'])
@jwt_required()
def delete_prediction(prediction_id):
    user_id = int(get_jwt_identity())
    prediction = Prediction.query.filter_by(id=prediction_id, user_id=user_id).first_or_404()
    from app.routes.history import _remove_file
    _remove_file(prediction)
    db.session.delete(prediction)
    db.session.commit()
    return success_response('Prediction deleted')
