from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import os

db = SQLAlchemy()
jwt = JWTManager()
bcrypt = Bcrypt()
migrate = Migrate()
limiter = Limiter(key_func=get_remote_address)

def create_app(config_name='development'):
    app = Flask(__name__)
    app.config.from_object(f'app.config.{config_name.capitalize()}Config')
    if config_name == 'production' and ('change-in-prod' in app.config['SECRET_KEY'] or 'change-in-prod' in app.config['JWT_SECRET_KEY']):
        raise RuntimeError('Set SECRET_KEY and JWT_SECRET_KEY environment variables before running in production')
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)  # one trusted proxy hop sets X-Forwarded-For (the real client IP)

    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)
    from app.utils import role_separation
    role_separation.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    from app.routes.auth import auth_bp
    from app.routes.predict import predict_bp
    from app.routes.recycling import recycling_bp
    from app.routes.centres import centres_bp
    from app.routes.environmental import environmental_bp
    from app.routes.analytics import analytics_bp
    from app.routes.reports import reports_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(predict_bp, url_prefix='/api/predict')
    app.register_blueprint(recycling_bp, url_prefix='/api/recycling')
    app.register_blueprint(centres_bp, url_prefix='/api/centres')
    app.register_blueprint(environmental_bp, url_prefix='/api/environmental')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

    # New feature modules: any app/routes/*.py exposing `blueprint` + `URL_PREFIX` is registered automatically.
    import importlib, pkgutil
    routes_pkg = importlib.import_module('app.routes')
    for mod_info in pkgutil.iter_modules(routes_pkg.__path__):
        mod = importlib.import_module(f'app.routes.{mod_info.name}')
        if hasattr(mod, 'blueprint') and hasattr(mod, 'URL_PREFIX'):
            app.register_blueprint(mod.blueprint, url_prefix=mod.URL_PREFIX)

    importlib.import_module('app.models')  # ensure every model is registered before create_all
    importlib.import_module('app.cli').register(app)
    return app
