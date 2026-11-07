from datetime import datetime, timedelta
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.community import Post, PostLike
from app.utils.helpers import success_response, error_response, paginate_query, log_activity
from app.services.community_moderation import validate_content, MAX_POSTS_PER_DAY

blueprint = Blueprint('community', __name__)
URL_PREFIX = '/api/community'

POST_TYPES = ('tip', 'achievement', 'general')


def _visible_query(query, model, viewer):
    if viewer and viewer.role == 'admin':
        return query
    return query.filter(model.status == 'visible')


@blueprint.route('/posts', methods=['GET'])
@jwt_required(optional=True)
def list_posts():
    identity = get_jwt_identity()
    viewer = User.query.get(int(identity)) if identity else None
    page = request.args.get('page', 1, type=int)
    post_type = request.args.get('type')
    q = request.args.get('q')
    my_city = request.args.get('my_city') == 'true'

    query = _visible_query(Post.query, Post, viewer)
    if post_type in POST_TYPES:
        query = query.filter(Post.type == post_type)
    if q:
        query = query.filter(db.or_(Post.title.ilike(f'%{q}%'), Post.body.ilike(f'%{q}%')))
    if my_city and viewer and viewer.profile and viewer.profile.city:
        query = query.filter(Post.city.ilike(viewer.profile.city))
    query = query.order_by(Post.created_at.desc())
    result = paginate_query(query, page)
    viewer_id = viewer.id if viewer else None
    result['items'] = [p.to_dict(viewer_id) for p in result['items']]
    return success_response('Posts retrieved', result)


@blueprint.route('/posts', methods=['POST'])
@jwt_required()
def create_post():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    data = request.get_json() or {}
    title = (data.get('title') or '').strip()
    body = (data.get('body') or '').strip()
    post_type = data.get('type', 'general')
    if post_type not in POST_TYPES:
        return error_response('Invalid post type')
    if not title or len(title) > 120:
        return error_response('Title is required and must be <= 120 chars')
    if not body or len(body) > 2000:
        return error_response('Body is required and must be <= 2000 chars')

    since = datetime.utcnow() - timedelta(days=1)
    count_today = Post.query.filter(Post.user_id == user_id, Post.created_at >= since).count()
    if count_today >= MAX_POSTS_PER_DAY:
        return error_response('Daily post limit reached', 429)

    err = validate_content(f'{title} {body}', user)
    if err:
        return error_response(err)

    post = Post(
        user_id=user_id, type=post_type, title=title, body=body,
        city=(data.get('city') or '').strip() or None,
        show_city=data.get('show_city', True),
        badge_code=data.get('badge_code'),
        prediction_count=data.get('prediction_count')
    )
    db.session.add(post)
    db.session.commit()
    log_activity(user_id, 'community_post_create', 'post', post.id)
    return success_response('Post created', post.to_dict(user_id), 201)


@blueprint.route('/posts/<int:post_id>', methods=['DELETE'])
@jwt_required()
def delete_post(post_id):
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    post = Post.query.get_or_404(post_id)
    if post.user_id != user_id and user.role != 'admin':
        return error_response('Not allowed', 403)
    db.session.delete(post)
    db.session.commit()
    return success_response('Post deleted')


@blueprint.route('/posts/<int:post_id>/like', methods=['POST'])
@jwt_required()
def toggle_like(post_id):
    user_id = int(get_jwt_identity())
    post = Post.query.get_or_404(post_id)
    existing = PostLike.query.filter_by(post_id=post_id, user_id=user_id).first()
    if existing:
        db.session.delete(existing)
        post.like_count = max(0, post.like_count - 1)
        liked = False
    else:
        db.session.add(PostLike(post_id=post_id, user_id=user_id))
        post.like_count += 1
        liked = True
    db.session.commit()
    return success_response('Like toggled', {'liked': liked, 'like_count': post.like_count})


