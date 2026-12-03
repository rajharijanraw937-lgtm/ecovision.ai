import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

os.environ.setdefault('FLASK_ENV', 'production')
os.environ.setdefault('SECRET_KEY', 'ecovision-vercel-secret-2026-academic-key')
os.environ.setdefault('JWT_SECRET_KEY', 'ecovision-vercel-jwt-2026-academic-signing')
# ponytail: SQLite in /tmp is wiped on cold start (admin re-seeded); set DATABASE_URL to a hosted DB for persistence
os.environ.setdefault('UPLOAD_FOLDER', '/tmp/uploads')
os.environ.setdefault('MODEL_PATH', 'ml/saved_models/waste_classifier_v4.tflite')
os.environ.setdefault('DATABASE_URL', 'sqlite:////tmp/ecovision.db')


def _error_app(tb):
    def wsgi(environ, start_response):
        start_response('500 Internal Server Error', [('Content-Type', 'text/plain')])
        return [tb.encode()]
    return wsgi


def _seed(flask_app, db):
    from app.models.user import User, UserProfile
    with flask_app.app_context():
        db.create_all()
        if not User.query.filter_by(email='admin@ecovision.ai').first():
            admin = User(email='admin@ecovision.ai', role='admin')
            admin.set_password('Admin@123')
            db.session.add(admin)
            db.session.flush()
            db.session.add(UserProfile(user_id=admin.id, full_name='EcoVision Admin', city='Sydney'))
            db.session.commit()


def _build():
    try:
        from app import create_app, db
        flask_app = create_app('production')
        _seed(flask_app, db)
        return flask_app
    except Exception:
        import traceback
        return _error_app(traceback.format_exc())


app = _build()
