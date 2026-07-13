"""
app/__init__.py
-----------------
Application factory for the Flask app.

We use the "Application Factory" pattern so the app can be created with
different configs (development/testing/production) and so Blueprints can
be registered cleanly without circular imports.
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf import CSRFProtect

from config import config_by_name

# ---------------------------------------------------------------------
# Extensions are created here (not bound to an app yet) so models and
# blueprints across the project can import them without circular imports.
# They get bound to the actual Flask app inside create_app().
# ---------------------------------------------------------------------
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(env_name=None):
    """
    Application factory.

    Args:
        env_name (str): 'development' | 'production' | 'testing'
                         Defaults to FLASK_ENV env var, or 'development'.

    Returns:
        Flask app instance, fully configured with extensions + blueprints.
    """
    env_name = env_name or os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[env_name])

    # -------------------------------------------------------------
    # Initialize extensions with the app
    # -------------------------------------------------------------
    db.init_app(app)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"          # redirect target if @login_required fails
    login_manager.login_message_category = "warning"
    login_manager.session_protection = "strong"       # ties session to IP/user-agent

    # Ensure upload / payslip / report directories exist
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["PAYSLIP_FOLDER"], exist_ok=True)
    os.makedirs(app.config["REPORTS_FOLDER"], exist_ok=True)

    # -------------------------------------------------------------
    # Register Blueprints (each module owns its own routes)
    # -------------------------------------------------------------
    from app.routes.auth_routes import auth_bp
    from app.routes.hr_routes import api_bp, hr_bp
    from app.routes.main_routes import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(hr_bp)
    app.register_blueprint(api_bp)

    # -------------------------------------------------------------
    # Flask-Login user loader
    # -------------------------------------------------------------
    from app.models.user_model import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # -------------------------------------------------------------
    # Global template context (available in every Jinja template)
    # -------------------------------------------------------------
    @app.context_processor
    def inject_globals():
        pending_leave_count = 0
        recent_notifications = []
        try:
            from flask_login import current_user
            from app.models.hr_models import LeaveRequest, Notification

            if current_user.is_authenticated:
                if current_user.is_admin():
                    pending_leave_count = LeaveRequest.query.filter_by(status="Pending").count()
                recent_notifications = Notification.query.order_by(Notification.created_at.desc()).limit(5).all()
        except Exception:
            # Keep templates renderable during first-time database setup.
            pass

        return {
            "company_name": app.config["COMPANY_NAME"],
            "pending_leave_count": pending_leave_count,
            "recent_notifications": recent_notifications,
        }

    return app
