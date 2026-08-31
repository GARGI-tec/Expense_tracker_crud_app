import pytest

from app import create_app
from models import db


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    yield app
    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, username, email="user@example.com", password="password123"):
    return client.post(
        "/register",
        data={
            "username": username,
            "email": email,
            "password": password,
            "confirm_password": password,
        },
        follow_redirects=True,
    )


def login(client, username, password="password123"):
    return client.post("/login", data={"username": username, "password": password}, follow_redirects=True)


def test_register_and_login(client):
    register(client, "alice", "alice@example.com")
    client.get("/logout")
    resp = login(client, "alice")
    assert b"Dashboard" in resp.data


def test_duplicate_username_rejected(client):
    register(client, "bob", "bob1@example.com")
    client.get("/logout")
    resp = register(client, "bob", "bob2@example.com")
    assert b"already taken" in resp.data


def test_add_expense_appears_in_list(client):
    register(client, "carol", "carol@example.com")
    client.post(
        "/expenses/new",
        data={"amount": "42.50", "category": "Food", "description": "Groceries", "expense_date": "2026-01-15"},
        follow_redirects=True,
    )
    resp = client.get("/expenses")
    assert b"Groceries" in resp.data
    assert b"42.50" in resp.data


def test_user_cannot_edit_another_users_expense(client):
    register(client, "dave", "dave@example.com")
    client.post(
        "/expenses/new",
        data={"amount": "10.00", "category": "Bills", "description": "Rent", "expense_date": "2026-01-01"},
        follow_redirects=True,
    )
    resp = client.get("/expenses")
    expense_id = resp.data.decode().split("/expenses/")[1].split("/edit")[0]

    client.get("/logout")
    register(client, "eve", "eve@example.com")

    resp = client.get(f"/expenses/{expense_id}/edit")
    assert resp.status_code == 404

    resp = client.post(f"/expenses/{expense_id}/delete")
    assert resp.status_code == 404
