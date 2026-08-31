import os
from collections import defaultdict

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user

from forms import ExpenseForm, LoginForm, RegisterForm
from models import Expense, User, db

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-insecure-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(BASE_DIR, 'expenses.db')}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.route("/")
    def index():
        return redirect(url_for("dashboard") if current_user.is_authenticated else url_for("login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = RegisterForm()
        if form.validate_on_submit():
            if User.query.filter_by(username=form.username.data).first():
                flash("That username is already taken.", "error")
                return render_template("register.html", form=form)
            if User.query.filter_by(email=form.email.data).first():
                flash("That email is already registered.", "error")
                return render_template("register.html", form=form)
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("dashboard"))
        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(username=form.username.data).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                return redirect(url_for("dashboard"))
            flash("Invalid username or password.", "error")
        return render_template("login.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        expenses = (
            Expense.query.filter_by(user_id=current_user.id).order_by(Expense.expense_date.desc()).all()
        )
        total = sum(e.amount for e in expenses)
        by_category = defaultdict(float)
        for e in expenses:
            by_category[e.category] += e.amount
        return render_template(
            "dashboard.html",
            expenses=expenses[:5],
            total=total,
            categories=list(by_category.keys()),
            category_totals=list(by_category.values()),
        )

    @app.route("/expenses")
    @login_required
    def expenses():
        all_expenses = (
            Expense.query.filter_by(user_id=current_user.id).order_by(Expense.expense_date.desc()).all()
        )
        return render_template("expenses.html", expenses=all_expenses)

    @app.route("/expenses/new", methods=["GET", "POST"])
    @login_required
    def new_expense():
        form = ExpenseForm()
        if form.validate_on_submit():
            expense = Expense(
                user_id=current_user.id,
                amount=form.amount.data,
                category=form.category.data,
                description=form.description.data,
                expense_date=form.expense_date.data,
            )
            db.session.add(expense)
            db.session.commit()
            flash("Expense added.", "success")
            return redirect(url_for("expenses"))
        return render_template("expense_form.html", form=form, title="Add Expense")

    @app.route("/expenses/<int:expense_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_expense(expense_id):
        expense = db.session.get(Expense, expense_id)
        if expense is None or expense.user_id != current_user.id:
            abort(404)
        form = ExpenseForm(obj=expense)
        if form.validate_on_submit():
            form.populate_obj(expense)
            db.session.commit()
            flash("Expense updated.", "success")
            return redirect(url_for("expenses"))
        return render_template("expense_form.html", form=form, title="Edit Expense")

    @app.route("/expenses/<int:expense_id>/delete", methods=["POST"])
    @login_required
    def delete_expense(expense_id):
        expense = db.session.get(Expense, expense_id)
        if expense is None or expense.user_id != current_user.id:
            abort(404)
        db.session.delete(expense)
        db.session.commit()
        flash("Expense deleted.", "success")
        return redirect(url_for("expenses"))

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, use_reloader=False)
