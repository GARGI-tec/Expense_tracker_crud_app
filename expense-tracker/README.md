# ExpenseTrail

A traditional fullstack CRUD web app with user accounts — track expenses,
categorize them, and see a spending breakdown. Each user can only see and
edit their own data.

## Why this project

Most fresher portfolios lean entirely on one stack. This one is
deliberately different from my other two projects (which use Streamlit
for AI/RAG apps): a server-rendered Flask app with session-based auth,
a relational database, and standard HTML templates — the classic
fullstack pattern most job postings still expect at least one example of.

## Stack
- **Backend:** Flask (application factory pattern)
- **Database:** SQLite via Flask-SQLAlchemy
- **Auth:** Flask-Login (session-based) + Werkzeug password hashing
- **Forms & validation:** Flask-WTF / WTForms (with CSRF protection)
- **Frontend:** Server-rendered Jinja2 templates + Bootstrap 5
- **Charts:** Chart.js (spending-by-category doughnut chart)
- **Testing:** pytest with Flask's test client

## Features
- Register / log in / log out
- Add, edit, and delete expenses (amount, category, description, date)
- Dashboard: total spent, category breakdown chart, recent expenses
- **Authorization, not just authentication:** every expense route checks
  that the expense belongs to the logged-in user — a user cannot view,
  edit, or delete another user's data, even by guessing a URL.

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env   # fill in a random SECRET_KEY
python app.py
```
Visit `http://localhost:5000`.

## Tests
```bash
pytest tests/ -v
```
4 tests cover registration, duplicate-username rejection, expense
creation, and — the important one — that a second user gets a 404 when
trying to view or delete the first user's expense by guessing its URL.
This was also verified manually in-browser, not just in the test suite.

## Design choices
- **Session auth over JWT:** simpler to explain and reason about for a
  server-rendered app with no separate frontend/API split.
- **Authorization checked per-route, not just per-page:** the check is
  `expense.user_id != current_user.id`, applied on every read/edit/delete
  — not just hiding links in the UI, which would be trivially bypassed
  by typing a URL directly.
- **Fixed category list** instead of free text, so the spending
  breakdown chart stays meaningful instead of being fragmented by typos.

## Limitations
- SQLite is fine for a demo; a real deployment would use Postgres.
- No password reset flow (out of scope for a portfolio project).
- No pagination on the expense list — fine at demo scale, would need it
  for a user with thousands of entries.
