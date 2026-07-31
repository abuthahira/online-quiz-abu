# admin/__init__.py
#
# Blueprint for admin-only routes: managing quizzes/questions and
# viewing all users' results.

from flask import Blueprint

admin_bp = Blueprint("admin", __name__, template_folder="../templates/admin")

from admin import routes  # noqa: E402,F401
