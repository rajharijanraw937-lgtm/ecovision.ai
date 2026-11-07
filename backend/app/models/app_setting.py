"""Admin-editable runtime settings (key/value), e.g. the AI confidence thresholds. Defaults live in services/settings_service.py."""
from datetime import datetime
from app import db


class AppSetting(db.Model):
    __tablename__ = 'app_settings'
    key = db.Column(db.String(60), primary_key=True)
    value = db.Column(db.String(500), nullable=False)
    updated_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
