import os

# BASE_DIR = absolute path to this project's root folder.
# We use it to build a reliable path to the SQLite database file,
# no matter where you run "python app.py" from.
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Central configuration class for our Flask app.
    Flask reads these as UPPERCASE attributes via app.config['KEY_NAME'].
    """

    # SECRET_KEY is used by Flask to sign session cookies and protect
    # against tampering. In a REAL production app, load this from an
    # environment variable instead of hardcoding it. For learning
    # purposes, a hardcoded value is fine.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-this-in-production")

    # SQLALCHEMY_DATABASE_URI tells Flask-SQLAlchemy where our database lives.
    # "sqlite:///" + path means: use SQLite, stored as a single file on disk.
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "quiz.db")

    # Disables a Flask-SQLAlchemy feature we don't need (event tracking),
    # which just saves memory and avoids a console warning.
    SQLALCHEMY_TRACK_MODIFICATIONS = False
