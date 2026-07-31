# app.py
#
# This is the entry point of our application. Running "python app.py"
# starts the Flask development server.
#
# We use the "Application Factory" pattern: instead of creating the
# Flask app as a global variable, we build it inside a function
# (create_app). This avoids circular imports between blueprints,
# models, and the app itself, and makes testing easier later on.

from flask import Flask, redirect, url_for
from werkzeug.security import generate_password_hash

from config import Config
from extensions import db, login_manager


def create_app():
    """Builds and configures the Flask application, then returns it."""

    app = Flask(__name__)
    app.config.from_object(Config)

    # --- Attach extensions to this app instance ---
    db.init_app(app)
    login_manager.init_app(app)

    # If someone who isn't logged in visits a @login_required page,
    # Flask-Login sends them here automatically.
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "info"

    # --- Tell Flask-Login how to load a user from the session cookie ---
    # We import User here (inside the function) rather than at the top
    # of the file, to avoid circular-import issues with extensions.py.
    from models.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # --- Register our blueprints ---
    from auth import auth_bp
    from quiz import quiz_bp
    from admin import admin_bp

    app.register_blueprint(auth_bp)          # routes: /register, /login, /logout
    app.register_blueprint(quiz_bp)          # routes: /dashboard, /quiz/<id>/take, ...
    app.register_blueprint(admin_bp, url_prefix="/admin")  # routes: /admin/dashboard, ...

    # --- A friendly landing page: "/" just redirects to the login page ---
    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

    # --- Create database tables (if they don't exist yet) and seed an admin ---
    with app.app_context():
        db.create_all()
        _seed_default_admin()

    return app


def _seed_default_admin():
    """
    Creates one default admin account the very first time the app runs,
    so you have a way to log in to the admin panel immediately.

    IMPORTANT: change this password after your first login in any
    real deployment! This is for local learning/demo purposes only.
    """
    from models.models import User

    admin_exists = User.query.filter_by(username="admin").first()
    if not admin_exists:
        default_admin = User(
            username="admin",
            password_hash=generate_password_hash("admin123"),
            is_admin=True,
        )
        db.session.add(default_admin)
        db.session.commit()
        print("=" * 60)
        print("Default admin account created:")
        print("   username: admin")
        print("   password: admin123")
        print("Please change this after logging in for the first time!")
        print("=" * 60)


# This block only runs when you execute "python app.py" directly
# (it does NOT run if this file is imported elsewhere, e.g. by tests).
if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
