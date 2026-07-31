# auth/routes.py
#
# Handles: user registration, login, and logout.

from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from auth import auth_bp
from extensions import db
from models.models import User


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """
    GET  -> show the registration form.
    POST -> validate input, create the user, then send them to login.
    """
    # If someone who is already logged in visits /register, just
    # redirect them to their dashboard instead of showing the form again.
    if current_user.is_authenticated:
        return redirect(url_for("quiz.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # --- Basic validation ---
        if not username or not password:
            flash("Username and password are required.", "danger")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("That username is already taken. Please choose another.", "danger")
            return redirect(url_for("auth.register"))

        # --- Create the new user ---
        # generate_password_hash() turns the plain password into a secure,
        # one-way hash. We NEVER store the raw password.
        new_user = User(
            username=username,
            password_hash=generate_password_hash(password),
            is_admin=False,  # new signups are always regular users
        )
        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully! You can now log in.", "success")
        return redirect(url_for("auth.login"))

    # GET request -> just show the empty form
    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    GET  -> show the login form.
    POST -> verify credentials and start a session if correct.
    """
    if current_user.is_authenticated:
        return redirect(url_for("quiz.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        # check_password_hash compares the plain password the user typed
        # against the stored hash — it never needs to "un-hash" anything.
        if user and check_password_hash(user.password_hash, password):
            login_user(user)  # Flask-Login sets the secure session cookie
            flash(f"Welcome back, {user.username}!", "success")

            # Send admins to the admin dashboard, everyone else to
            # the regular quiz dashboard.
            if user.is_admin:
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("quiz.dashboard"))

        flash("Invalid username or password.", "danger")
        return redirect(url_for("auth.login"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    """Logs the current user out and clears their session."""
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
