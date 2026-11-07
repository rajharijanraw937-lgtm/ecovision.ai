"""Profile picture upload/serve. Images are verified and re-encoded with Pillow (strips metadata/payloads)."""
import os
from io import BytesIO
from flask import Blueprint, request, send_file, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from PIL import Image, UnidentifiedImageError
from app import db
from app.models.user import User, UserProfile
from app.utils.helpers import success_response, error_response

blueprint = Blueprint('avatar', __name__)
URL_PREFIX = '/api/auth/avatar'
MAX_BYTES = 2 * 1024 * 1024
ALLOWED_FORMATS = {'JPEG', 'PNG', 'WEBP'}


def _path(user_id):
    folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'avatars')
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, f'{int(user_id)}.png')


@blueprint.route('', methods=['POST'])
@jwt_required()
def upload():
    uid = int(get_jwt_identity())
    f = request.files.get('avatar')
    if not f:
        return error_response('No file uploaded (field "avatar")')
    data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        return error_response('Image too large (max 2 MB)', 413)
    try:
        img = Image.open(BytesIO(data))
        img.verify()  # detects truncated/corrupt files
        img = Image.open(BytesIO(data))
    except (UnidentifiedImageError, OSError, SyntaxError):
        return error_response('File is not a valid image', 422)
    if img.format not in ALLOWED_FORMATS:
        return error_response('Only JPG, PNG or WEBP images are allowed', 422)
    img = img.convert('RGB')
    img.thumbnail((512, 512))
    img.save(_path(uid), format='PNG')
    user = User.query.get(uid)
    profile = user.profile or UserProfile(user_id=uid, full_name=user.email.split('@')[0])
    profile.avatar_url = f'/api/auth/avatar/{uid}'
    db.session.add(profile)
    db.session.commit()
    return success_response('Profile picture updated', user.to_dict())


@blueprint.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def serve(user_id):
    path = _path(user_id)
    if not os.path.isfile(path):
        return error_response('No profile picture', 404)
    return send_file(os.path.abspath(path), mimetype='image/png')


@blueprint.route('', methods=['DELETE'])
@jwt_required()
def remove():
    uid = int(get_jwt_identity())
    path = _path(uid)
    if os.path.isfile(path):
        os.remove(path)
    user = User.query.get(uid)
    if user.profile:
        user.profile.avatar_url = None
        db.session.commit()
    return success_response('Profile picture removed', user.to_dict())
