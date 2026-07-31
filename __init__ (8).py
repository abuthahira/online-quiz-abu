# quiz/routes.py
#
# Handles: listing quizzes, taking a quiz, scoring it, showing the
# result, and showing a user's past result history.

from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from quiz import quiz_bp
from extensions import db
from models.models import Quiz, Question, Choice, Result


@quiz_bp.route("/dashboard")
@login_required
def dashboard():
    """Show every available quiz as a card the user can click to take."""
    quizzes = Quiz.query.order_by(Quiz.created_at.desc()).all()
    return render_template("quiz/dashboard.html", quizzes=quizzes)


@quiz_bp.route("/quiz/<int:quiz_id>/take", methods=["GET", "POST"])
@login_required
def take_quiz(quiz_id):
    """
    GET  -> show all questions in the quiz with radio-button choices.
    POST -> grade the submitted answers and save a Result row.
    """
    quiz = Quiz.query.get_or_404(quiz_id)

    if request.method == "POST":
        score = 0
        total_questions = len(quiz.questions)

        # Each question's radio group is named "question_<id>" in the
        # HTML form (see templates/quiz/take_quiz.html). We loop through
        # every question and check what the user picked.
        for question in quiz.questions:
            submitted_choice_id = request.form.get(f"question_{question.id}")

            if submitted_choice_id:
                selected_choice = Choice.query.get(int(submitted_choice_id))
                if selected_choice and selected_choice.is_correct:
                    score += 1
            # If a question was left unanswered, it simply counts as wrong.

        # Save this attempt so it shows up in the user's history.
        result = Result(
            user_id=current_user.id,
            quiz_id=quiz.id,
            score=score,
            total_questions=total_questions,
        )
        db.session.add(result)
        db.session.commit()

        return redirect(url_for("quiz.show_result", result_id=result.id))

    if not quiz.questions:
        flash("This quiz doesn't have any questions yet.", "warning")
        return redirect(url_for("quiz.dashboard"))

    return render_template("quiz/take_quiz.html", quiz=quiz)


@quiz_bp.route("/result/<int:result_id>")
@login_required
def show_result(result_id):
    """Show the score for one specific quiz attempt."""
    result = Result.query.get_or_404(result_id)

    # Security check: make sure users can only view their OWN results
    # (unless they're an admin, who can view anything).
    if result.user_id != current_user.id and not current_user.is_admin:
        flash("You don't have permission to view that result.", "danger")
        return redirect(url_for("quiz.dashboard"))

    percentage = round((result.score / result.total_questions) * 100) if result.total_questions else 0
    return render_template("quiz/result.html", result=result, percentage=percentage)


@quiz_bp.route("/history")
@login_required
def history():
    """Show every quiz attempt the CURRENT user has ever made, newest first."""
    results = (
        Result.query.filter_by(user_id=current_user.id)
        .order_by(Result.date_taken.desc())
        .all()
    )
    return render_template("quiz/history.html", results=results)
