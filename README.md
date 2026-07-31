# 📝 Online Quiz Application

A beginner-friendly online quiz application built with **Flask**, **SQLAlchemy**, **SQLite**, and **Bootstrap 5**.

Users can register, log in, take quizzes, and view their score history.
Admins can create quizzes, add questions, and view every user's results.

## ✨ Features

- User registration & login (secure password hashing via Werkzeug)
- Quiz dashboard with all available quizzes
- Take a quiz with single-choice (radio button) questions
- Automatic scoring on submission
- Personal result history per user
- Admin panel: create quizzes, add questions/choices, delete quizzes
- Admin view of all users' results
- Clean architecture using Flask Blueprints (`auth`, `quiz`, `admin`)

## 🛠️ Tech Stack

| Layer      | Technology            |
|------------|------------------------|
| Backend    | Python, Flask           |
| Database   | SQLite (via SQLAlchemy) |
| Auth       | Flask-Login              |
| Frontend   | Bootstrap 5, Jinja2      |

## 📁 Project Structure

```
quiz_app/
├── app.py                # Application factory & entry point
├── config.py              # App configuration (secret key, DB URI)
├── extensions.py          # Shared db / login_manager instances
├── requirements.txt
│
├── models/
│   └── models.py          # User, Quiz, Question, Choice, Result
│
├── auth/                  # Blueprint: register / login / logout
├── quiz/                  # Blueprint: dashboard / take quiz / history
├── admin/                 # Blueprint: manage quizzes / view results
│
├── templates/             # Jinja2 HTML templates (Bootstrap 5)
└── static/css/style.css   # Custom CSS overrides
```

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd quiz_app
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

The app will start at **http://127.0.0.1:5000**

On first run, the database (`quiz.db`) is created automatically, along with a default admin account:

```
username: admin
password: admin123
```

⚠️ **Change this password** after your first login in any real deployment.

## 🧪 How to Test

1. **Register** a new regular user account at `/register`.
2. **Log in as admin** (`admin` / `admin123`) and go to the **Admin Panel**.
3. Click **New Quiz**, give it a title, then add a few questions (each with 4 choices, one marked correct).
4. Log out, log back in as your **regular user**, and take the quiz from the dashboard.
5. Check your score, then visit **My History** to confirm the attempt was saved.
6. Log back in as admin and check **All Results** to see it listed there too.

## 📌 Notes for Learners

- Passwords are never stored in plain text — we use `generate_password_hash` / `check_password_hash`.
- The app uses the **Application Factory** pattern (`create_app()` in `app.py`) to avoid circular imports.
- Blueprints (`auth`, `quiz`, `admin`) keep routes organized by feature instead of one giant file.
- `cascade="all, delete-orphan"` in the models means deleting a quiz automatically cleans up its questions/choices/results.

## 📄 License

This project is provided for educational purposes — feel free to use, modify, and extend it.
