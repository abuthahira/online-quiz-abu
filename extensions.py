# extensions.py
#
# Why does this file exist?
# Flask-SQLAlchemy and Flask-Login objects (db, login_manager) need to be
# created ONCE and shared across the whole app (models, blueprints, app.py).
#
# If we created "db = SQLAlchemy()" directly inside app.py, then every
# blueprint file that needs "db" would have to import it FROM app.py —
# but app.py also needs to import the blueprints. That's a circular import,
# a classic beginner Flask trap.
#
# The fix: put shared objects in their own small file with no other
# project imports. Everyone (models, blueprints, app.py) imports from here.

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# db: our ORM connection. We'll attach it to the real app later using
# db.init_app(app) inside the application factory (see app.py).
db = SQLAlchemy()

# login_manager: handles "who is logged in" via secure session cookies.
# It powers @login_required and the current_user object used in templates.
login_manager = LoginManager()
