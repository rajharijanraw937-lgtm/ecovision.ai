from app import db


class PredictionImage(db.Model):
    """Compressed copy of a prediction's photo, kept in the DB because serverless disks are temporary."""
    __tablename__ = 'prediction_images'
    prediction_id = db.Column(db.Integer, db.ForeignKey('predictions.id', ondelete='CASCADE'), primary_key=True)
    mime = db.Column(db.String(32), nullable=False, default='image/jpeg')
    data = db.Column(db.LargeBinary, nullable=False)
