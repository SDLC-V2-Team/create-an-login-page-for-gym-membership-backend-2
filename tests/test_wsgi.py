"""Tests for the WSGI entry point and the gym membership login page."""
import pytest
from flask import Flask

import wsgi as wsgi_module
from wsgi import app


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False
    with app.test_client() as client:
        yield client


def test_app_is_flask_instance():
    """Happy path: wsgi.app should be a valid Flask application instance."""
    assert isinstance(app, Flask), "app must be a Flask instance"


def test_app_created():
    """Happy path: wsgi module exposes a non-None app object."""
    assert wsgi_module.app is not None


def test_login_page_get(client):
    """Happy path: GET /login should return 200 and contain login form elements."""
    response = client.get("/login")
    assert response.status_code == 200
    data = response.data.decode("utf-8")
    # The login page should contain a form with username/email and password fields
    assert any(keyword in data.lower() for keyword in ["login", "sign in", "email", "username"])


def test_login_post_valid_credentials(client):
    """Happy path: POST /login with valid credentials should redirect or return 200."""
    response = client.post(
        "/login",
        data={"username": "member@gym.com", "password": "ValidPass123"},
        follow_redirects=False,
    )
    # A successful login typically redirects (302) or returns 200
    assert response.status_code in (200, 302, 303)


def test_login_post_invalid_credentials(client):
    """Error path: POST /login with wrong credentials should not grant access."""
    response = client.post(
        "/login",
        data={"username": "wrong@gym.com", "password": "WrongPassword!"},
        follow_redirects=True,
    )
    data = response.data.decode("utf-8")
    # Should stay on login page or show an error message
    assert response.status_code in (200, 401, 403)
    assert any(
        keyword in data.lower()
        for keyword in ["invalid", "incorrect", "error", "login", "sign in", "wrong"]
    )


def test_login_post_empty_fields(client):
    """Edge case: POST /login with empty fields should return an error or stay on login page."""
    response = client.post(
        "/login",
        data={"username": "", "password": ""},
        follow_redirects=True,
    )
    data = response.data.decode("utf-8")
    # Should not grant access; should show validation error or stay on login page
    assert response.status_code in (200, 400, 401, 422)
    assert any(
        keyword in data.lower()
        for keyword in ["required", "invalid", "error", "login", "sign in", "field"]
    )