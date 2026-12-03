import os
from datetime import timedelta

class BaseConfig:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-change-in-prod')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-change-in-prod')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', 'uploads')
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))
    MODEL_PATH = os.environ.get('MODEL_PATH', 'ml/saved_models/waste_classifier_v4.tflite')
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}

class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'mysql+pymysql://root:password@localhost:3306/ecovision_db'
    )

class ProductionConfig(BaseConfig):
    DEBUG = False
    # Use MySQL if DATABASE_URL is set, otherwise fall back to SQLite
    _db_url = os.environ.get('DATABASE_URL')
    if _db_url and _db_url.startswith('mysql://'):
        _db_url = _db_url.replace('mysql://', 'mysql+pymysql://', 1)
    SQLALCHEMY_DATABASE_URI = _db_url or 'sqlite:///ecovision_prod.db'

class TestingConfig(BaseConfig):
    TESTING = True
    NOTIFY_SYNC = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    JWT_SECRET_KEY = 'test-secret'
    RATELIMIT_ENABLED = False
