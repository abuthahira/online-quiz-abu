# auth/__init__.py
#
# This creates the Blueprint object for authentication-related routes
# (register, login, logout). We define it here (not in routes.py)
# so other files can do "from auth import auth_bp" cleanly.

from flask import Blueprint

auth_bp = Blueprint("auth", __name__, template_folder="../templates/auth")

# Import routes AFTER creating the blueprint, so the route decorators
# (@auth_bp.route(...)) in routes.py can attach themselves to auth_bp.
from auth import routes  # noqa: E402,F401
