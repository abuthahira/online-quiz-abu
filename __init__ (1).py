# admin/routes.py
#
# Handles: the admin dashboard, creating/deleting quizzes, adding
# questions with choices, and viewing every user's results.

from functools import wraps
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from admin import admin_bp
from extensions import db
from models.models import Quiz, Question, Choice, Result


def admin_required(view_func):
    """
    Custom decorator that blocks access unless the logged-in user
    has is_admin=True. We stack this UNDER @login_required so we
    first confirm they're logged in at all, then confirm they're an admin.
    """
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)  # "403 Forbidden" — logged in, but not allowed here
        return view_func(*args, **kwargs)
    return wrapped_view


@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    """Show every quiz in the system with options to manage each one."""
    quizzes = Quiz.query.order_by(Quiz.created_at.desc()).all()
    return render_template("admin/dashboard.html", quizzes=quizzes)


@admin_bp.route("/quiz/new", methods=["GET", "POST"])
@login_required
@admin_required
def create_quiz():
    """GET -> show 'new quiz' form. POST -> save the quiz."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        if not title:
            flash("Quiz title is required.", "danger")
            return redirect(url_for("admin.create_quiz"))

        new_quiz = Quiz(
            title=title,
            description=description,
            created_by=current_user.id,
        )
        db.session.add(new_quiz)
        db.session.commit()

        flash(f"Quiz '{title}' created! Now add some questions to it.", "success")
        return redirect(url_for("admin.add_question", quiz_id=new_quiz.id))

    return render_template("admin/create_quiz.html")


@admin_bp.route("/quiz/<int:quiz_id>/add-question", methods=["GET", "POST"])
@login_required
@admin_required
def add_question(quiz_id):
    """
    GET  -> show a form: 1 question text + 4 choice fields + which is correct.
    POST -> save the question and its choices, then let the admin add
            another question right away (common quiz-builder pattern).
    """
    quiz = Quiz.query.get_or_404(quiz_id)

    if request.method == "POST":
        question_text = request.form.get("question_text", "").strip()
        choice_texts = [
            request.form.get("choice_1", "").strip(),
            request.form.get("choice_2", "").strip(),
            request.form.get("choice_3", "").strip(),
            request.form.get("choice_4", "").strip(),
        ]
        # "correct_choice" radio button tells us which of the 4 is correct
        # (its value will be "1", "2", "3", or "4").
        correct_index = request.form.get("correct_choice")

        if not question_text or not all(choice_texts) or not correct_index:
            flash("Please fill in the question and all 4 choices, and mark one as correct.", "danger")
            return redirect(url_for("admin.add_question", quiz_id=quiz.id))

        new_question = Question(quiz_id=quiz.id, question_text=question_text)
        db.session.add(new_question)
        db.session.flush()  # lets us use new_question.id before the final commit

        for i, text in enumerate(choice_texts, start=1):
            choice = Choice(
                question_id=new_question.id,
                choice_text=text,
                is_correct=(str(i) == correct_index),
            )
            db.session.add(choice)

        db.session.commit()
        flash("Question added!", "success")
        return redirect(url_for("admin.add_question", quiz_id=quiz.id))

    return render_template("admin/add_question.html", quiz=quiz)


@admin_bp.route("/quiz/<int:quiz_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_quiz(quiz_id):
    """
    Deletes a quiz. Because of cascade="all, delete-orphan" set up in
    models.py, this also automatically deletes its questions, choices,
    and any results tied to it.
    """
    quiz = Quiz.query.get_or_404(quiz_id)
    db.session.delete(quiz)
    db.session.commit()
    flash(f"Quiz '{quiz.title}' was deleted.", "info")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/results")
@login_required
@admin_required
def all_results():
    """Admin-only view of EVERY result from EVERY user, newest first."""
    results = Result.query.order_by(Result.date_taken.desc()).all()
    return render_template("admin/results.html", results=results)
