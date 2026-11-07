from datetime import datetime, timedelta
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.community import Post, Comment
from app.utils.helpers import success_response, error_response
from app.services.community_moderation import validate_content, MAX_COMMENTS_PER_DAY

blueprint = Blueprint('community_comments', __name__)
URL_PREFIX = '/api/community'


def _visible_query(query, model, viewer):
    if viewer and viewer.role == 'admin':
        return query
    return query.filter(model.status == 'visible')


@blueprint.route('/posts/<int:post_id>/comments', methods=['GET'])
@jwt_required(optional=True)
def list_comments(post_id):
    identity = get_jwt_identity()
    viewer = User.query.get(int(identity)) if identity else None
    query = _visible_query(Comment.query.filter_by(post_id=post_id), Comment, viewer)
    comments = query.order_by(Comment.created_at.asc()).all()
    viewer_id = viewer.id if viewer else None
    return success_response('Comments retrieved', [c.to_dict(viewer_id) for c in comments])


@blueprint.route('/posts/<int:post_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(post_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    Post.query.get_or_404(post_id)
    data = request.get_json() or {}
    body = (data.get('body') or '').strip()
    if not body or len(body) > 500:
        return error_response('Comment is required and must be <= 500 chars')

    since = datetime.utcnow() - timedelta(days=1)
    count_today = Comment.query.filter(Comment.user_id == user_id, Comment.created_at >= since).count()
    if count_today >= MAX_COMMENTS_PER_DAY:
        return error_response('Daily comment limit reached', 429)

    err = validate_content(body, user)
    if err:
        return error_response(err)

    comment = Comment(post_id=post_id, user_id=user_id, body=body)
    db.session.add(comment)
    db.session.commit()
    return success_response('Comment added', comment.to_dict(user_id), 201)


@blueprint.route('/comments/<int:comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(comment_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    comment = Comment.query.get_or_404(comment_id)
    if comment.user_id != user_id and user.role != 'admin':
        return error_response('Not allowed', 403)
    db.session.delete(comment)
    db.session.commit()
    return success_response('Comment deleted')
