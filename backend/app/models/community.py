from app import db
from datetime import datetime


def display_name(profile):
    if not profile or not profile.full_name:
        return 'Member'
    parts = profile.full_name.strip().split()
    if not parts:
        return 'Member'
    first = parts[0]
    initial = f'{parts[-1][0].upper()}.' if len(parts) > 1 else ''
    return f'{first} {initial}'.strip()


class Post(db.Model):
    __tablename__ = 'community_posts'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    type = db.Column(db.String(20), default='general')  # tip | achievement | general
    title = db.Column(db.String(120), nullable=False)
    body = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(100))
    show_city = db.Column(db.Boolean, default=True)
    badge_code = db.Column(db.String(50))
    prediction_count = db.Column(db.Integer)
    status = db.Column(db.String(20), default='visible')  # visible | hidden | removed
    like_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    likes = db.relationship('PostLike', backref='post', lazy='dynamic', cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='post', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self, viewer_id=None):
        from app.models.user import User
        author = User.query.get(self.user_id)
        profile = author.profile if author else None
        liked = False
        if viewer_id is not None:
            liked = self.likes.filter_by(user_id=viewer_id).first() is not None
        return {
            'id': self.id,
            'author': display_name(profile),
            'type': self.type,
            'title': self.title,
            'body': self.body,
            'city': self.city if self.show_city else None,
            'badge_code': self.badge_code,
            'prediction_count': self.prediction_count,
            'status': self.status,
            'like_count': self.like_count,
            'comment_count': self.comments.count(),
            'liked_by_me': liked,
            'is_mine': viewer_id == self.user_id,
            'created_at': self.created_at.isoformat()
        }


class PostLike(db.Model):
    __tablename__ = 'community_post_likes'
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('community_posts.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('post_id', 'user_id'),)


class Comment(db.Model):
    __tablename__ = 'community_comments'
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('community_posts.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    body = db.Column(db.String(500), nullable=False)
    status = db.Column(db.String(20), default='visible')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, viewer_id=None):
        from app.models.user import User
        author = User.query.get(self.user_id)
        profile = author.profile if author else None
        return {
            'id': self.id,
            'post_id': self.post_id,
            'author': display_name(profile),
            'body': self.body,
            'status': self.status,
            'is_mine': viewer_id == self.user_id,
            'created_at': self.created_at.isoformat()
        }


class Report(db.Model):
    __tablename__ = 'community_reports'
    id = db.Column(db.Integer, primary_key=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_type = db.Column(db.String(20), nullable=False)  # post | comment | event
    item_id = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(20), nullable=False)  # spam | offensive | misinformation | other
    details = db.Column(db.String(500))
    status = db.Column(db.String(20), default='open')  # open | resolved
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('reporter_id', 'item_type', 'item_id'),)

    def to_dict(self):
        return {
            'id': self.id,
            'reporter_id': self.reporter_id,
            'item_type': self.item_type,
            'item_id': self.item_id,
            'reason': self.reason,
            'details': self.details,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }
