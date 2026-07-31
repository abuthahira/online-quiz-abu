# models/models.py
#
# This file defines our database tables as Python classes.
# Each class = one table. Each attribute = one column.
# SQLAlchemy translates these classes into real SQLite tables for us.

from datetime import datetime
from flask_login import UserMixin

from extensions import db


class User(db.Model, UserMixin):
    """
    Represents a person who can log in: either a normal quiz-taker
    or an admin (is_admin=True).

    UserMixin (from Flask-Login) adds the methods Flask-Login needs,
    like is_authenticated, is_active, get_id(), etc. — so we don't
    have to write them ourselves.
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)

    # We NEVER store plain-text passwords. This column holds a
    # one-way hash produced by werkzeug's generate_password_hash().
    password_hash = db.Column(db.String(255), nullable=False)

    # Distinguishes admins (who manage quizzes) from regular users.
    is_admin = db.Column(db.Boolean, default=False, nullable=False)

    # One user can have many quiz results (one-to-many relationship).
    # "backref" lets us access result.user from the other side too.
    results = db.relationship("Result", backref="user", lazy=True)

    def __repr__(self):
        return f"<User {self.username}>"


class Quiz(db.Model):
    """
    Represents a single quiz, e.g. "Python Basics".
    A quiz contains many Questions.
    """
    __tablename__ = "quizzes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Track which admin created this quiz.
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # cascade="all, delete-orphan" means: if a Quiz is deleted,
    # automatically delete its Questions too (avoids orphaned rows).
    questions = db.relationship(
        "Question", backref="quiz", lazy=True, cascade="all, delete-orphan"
    )
    results = db.relationship(
        "Result", backref="quiz", lazy=True, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Quiz {self.title}>"


class Question(db.Model):
    """
    Represents one question that belongs to a Quiz.
    A question has multiple Choices, exactly one of which is correct.
    """
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    question_text = db.Column(db.String(500), nullable=False)

    choices = db.relationship(
        "Choice", backref="question", lazy=True, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Question {self.question_text[:30]}>"


class Choice(db.Model):
    """
    Represents one possible answer to a Question.
    is_correct marks whether this is the right answer.
    """
    __tablename__ = "choices"

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    choice_text = db.Column(db.String(300), nullable=False)
    is_correct = db.Column(db.Boolean, default=False, nullable=False)

    def __repr__(self):
        return f"<Choice {self.choice_text[:30]} correct={self.is_correct}>"


class Result(db.Model):
    """
    Stores the outcome of one user taking one quiz.
    We keep every attempt, so a user can have many Results for the
    same quiz (their history).
    """
    __tablename__ = "results"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)

    score = db.Column(db.Integer, nullable=False)       # number of correct answers
    total_questions = db.Column(db.Integer, nullable=False)  # total questions in that quiz
    date_taken = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Result user={self.user_id} quiz={self.quiz_id} score={self.score}/{self.total_questions}>"
