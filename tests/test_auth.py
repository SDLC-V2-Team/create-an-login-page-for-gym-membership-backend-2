"""Tests for the authentication flow (register, login, logout, protection)."""


def test_register_and_login(client):
    # Register a new member.
    resp = client.post(
        "/register",
        data={"username": "alice", "email": "alice@example.com", "password": "strongpass1"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Please log in" in resp.data

    # Log in with correct credentials.
    resp = client.post(
        "/login",
        data={"username": "alice", "password": "strongpass1"},
        follow_redirects=True,
    )
    assert b"Welcome" in resp.data


def test_login_wrong_password(client):
    client.post(
        "/register",
        data={"username": "bob", "email": "bob@example.com", "password": "strongpass1"},
    )
    resp = client.post(
        "/login", data={"username": "bob", "password": "wrongpass"}
    )
    assert b"Invalid username or password" in resp.data


def test_dashboard_requires_login(client):
    resp = client.get("/dashboard", follow_redirects=True)
    assert b"Please log in" in resp.data


def test_duplicate_registration(client):
    data = {"username": "carol", "email": "carol@example.com", "password": "strongpass1"}
    client.post("/register", data=data)
    resp = client.post("/register", data=data)
    assert b"already exists" in resp.data
