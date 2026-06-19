"""Tests for app/routes/auth.py — authentication blueprint."""
import pytest
from unittest.mock import MagicMock, patch

from flask import Flask, session
from app.routes.auth import auth_bp


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def app():
    """Minimal Flask application wired up with the auth blueprint."""
    app = Flask(__name__, template_folder="templates")
    app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=False,
    )
    app.register_blueprint(auth_bp)

    # Provide minimal Jinja2 templates so render_template won't fail.
    from jinja2 import DictLoader
    app.jinja_loader = DictLoader(
        {
            "login.html": "<html>login</html>",
            "register.html": "<html>register</html>",
            "dashboard.html": "<html>dashboard {{ username }}</html>",
        }
    )
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


# ---------------------------------------------------------------------------
# Helper factories
# ---------------------------------------------------------------------------

def _make_user(id_=1, username="gymuser", password_ok=True):
    user = MagicMock()
    user.id = id_
    user.username = username
    user.check_password.return_value = password_ok
    return user


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestIndex:
    """/ root endpoint."""

    def test_index_redirects_to_login_when_anonymous(self, client):
        """Anonymous users should be sent to the login page."""
        response = client.get("/")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_index_redirects_to_dashboard_when_logged_in(self, client):
        """Authenticated users should be redirected to the dashboard."""
        with client.session_transaction() as sess:
            sess["user_id"] = 1

        response = client.get("/")
        assert response.status_code == 302
        assert "/dashboard" in response.headers["Location"]


class TestRegister:
    """Registration endpoint."""

    def test_register_get_returns_form(self, client):
        """GET /register should return 200 with the registration page."""
        response = client.get("/register")
        assert response.status_code == 200
        assert b"register" in response.data

    @patch("app.routes.auth.User")
    def test_register_post_happy_path(self, mock_user_cls, client):
        """Valid POST should create user and redirect to login."""
        mock_user_cls.create.return_value = None  # no exception

        response = client.post(
            "/register",
            data={
                "username": "newgymuser",
                "email": "new@gym.com",
                "password": "strongpass123",
            },
        )
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]
        mock_user_cls.create.assert_called_once_with(
            "newgymuser", "new@gym.com", "strongpass123"
        )

    def test_register_post_short_password(self, client):
        """Password shorter than 8 characters should not create an account."""
        response = client.post(
            "/register",
            data={
                "username": "gymuser",
                "email": "user@gym.com",
                "password": "short",
            },
        )
        # Should re-render the registration form (200) with an error flash.
        assert response.status_code == 200
        assert b"register" in response.data

    def test_register_post_missing_username(self, client):
        """Missing username field should flash an error and stay on the page."""
        response = client.post(
            "/register",
            data={"username": "", "email": "x@gym.com", "password": "password123"},
        )
        assert response.status_code == 200

    @patch("app.routes.auth.User")
    def test_register_post_duplicate_user_raises_value_error(self, mock_user_cls, client):
        """ValueError from User.create should be caught and shown as error flash."""
        mock_user_cls.create.side_effect = ValueError("Username already taken.")

        response = client.post(
            "/register",
            data={
                "username": "existing",
                "email": "existing@gym.com",
                "password": "password123",
            },
        )
        assert response.status_code == 200  # stays on register page


class TestLogin:
    """Login endpoint."""

    def test_login_get_returns_form(self, client):
        """GET /login should return the login page with 200."""
        response = client.get("/login")
        assert response.status_code == 200
        assert b"login" in response.data

    @patch("app.routes.auth.User")
    def test_login_post_happy_path(self, mock_user_cls, client, app):
        """Valid credentials should set session and redirect to dashboard."""
        mock_user_cls.get_by_username.return_value = _make_user()

        response = client.post(
            "/login",
            data={"username": "gymuser", "password": "correctpassword"},
        )
        assert response.status_code == 302
        assert "/dashboard" in response.headers["Location"]

        with client.session_transaction() as sess:
            assert sess["user_id"] == 1
            assert sess["username"] == "gymuser"

    @patch("app.routes.auth.User")
    def test_login_post_invalid_password(self, mock_user_cls, client):
        """Wrong password should flash error and stay on login page."""
        mock_user_cls.get_by_username.return_value = _make_user(password_ok=False)

        response = client.post(
            "/login",
            data={"username": "gymuser", "password": "wrongpassword"},
        )
        assert response.status_code == 200
        assert b"login" in response.data

    @patch("app.routes.auth.User")
    def test_login_post_unknown_user(self, mock_user_cls, client):
        """Unknown username should flash error and stay on login page."""
        mock_user_cls.get_by_username.return_value = None

        response = client.post(
            "/login",
            data={"username": "nobody", "password": "irrelevant"},
        )
        assert response.status_code == 200


class TestLogout:
    """Logout endpoint."""

    def test_logout_clears_session_and_redirects(self, client):
        """Logout should clear the session and redirect to login."""
        with client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["username"] = "gymuser"

        response = client.get("/logout")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

        with client.session_transaction() as sess:
            assert "user_id" not in sess


class TestDashboard:
    """Dashboard endpoint."""

    def test_dashboard_requires_login(self, client):
        """Anonymous requests to /dashboard should be redirected to login."""
        response = client.get("/dashboard")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_dashboard_accessible_when_logged_in(self, client):
        """Authenticated users should see the dashboard (200)."""
        with client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["username"] = "gymuser"

        response = client.get("/dashboard")
        assert response.status_code == 200
        assert b"dashboard" in response.data