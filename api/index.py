import sys, os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

os.environ.setdefault('FLASK_ENV', 'production')
os.environ.setdefault('SECRET_KEY', os.environ.get('SECRET_KEY', 'ecovision-vercel-secret-2026'))
os.environ.setdefault('JWT_SECRET_KEY', os.environ.get('JWT_SECRET_KEY', 'ecovision-vercel-jwt-2026'))
# SQLite in /tmp (persists within warm instance, re-seeds on cold start)
os.environ.setdefault('DATABASE_URL', 'sqlite:////tmp/ecovision.db')

from app import create_app, db

app = create_app('production')

def _init_db():
    with app.app_context():
        db.create_all()
        try:
            from app.models.user import User, UserProfile
            if not User.query.filter_by(email='admin@ecovision.ai').first():
                admin = User(email='admin@ecovision.ai', role='admin')
                admin.set_password('Admin@123')
                db.session.add(admin)
                db.session.flush()
                db.session.add(UserProfile(user_id=admin.id, full_name='EcoVision Admin', city='Sydney'))
                db.session.commit()
        except Exception as e:
            print('Seed error:', e)

_init_db()

# Vercel WSGI handler
handler = app
