"""Tests for app/models/user.py — User model with bcrypt and SQLite CRUD."""
import sqlite3
import pytest

from app.models.user import User


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def app():
    """Create a minimal Flask app with an in-memory SQLite database."""
    from flask import Flask
    flask_app = Flask(__name__)
    flask_app.config["TESTING"] = True
    flask_app.config["BCRYPT_ROUNDS"] = 4  # fast rounds for tests
    flask_app.config["DATABASE"] = ":memory:"
    return flask_app


@pytest.fixture
def app_ctx(app):
    """Push an application context so current_app and get_db work."""
    with app.app_context():
        _init_db()
        yield app


def _init_db():
    """Create the users table in the current in-memory DB."""
    from app.db import get_db
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE,
            email         TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestUserCreate:
    def test_create_user_happy_path(self, app_ctx):
        """Creating a new user returns a User object with correct attributes."""
        user = User.create("alice", "alice@gym.com", "SecurePass1!")

        assert user is not None
        assert user.id is not None
        assert user.username == "alice"
        assert user.email == "alice@gym.com"
        # password should be stored hashed, not in plaintext
        assert user.password_hash != "SecurePass1!"

    def test_create_duplicate_user_raises_value_error(self, app_ctx):
        """Creating a user with a duplicate username raises ValueError."""
        User.create("bob", "bob@gym.com", "Pass123!")

        with pytest.raises(ValueError, match="Username or email already exists."):
            User.create("bob", "bob_other@gym.com", "AnotherPass!")


class TestUserPassword:
    def test_check_password_correct(self, app_ctx):
        """check_password returns True for the correct plaintext password."""
        user = User.create("carol", "carol@gym.com", "MySecret99")

        assert user.check_password("MySecret99") is True

    def test_check_password_wrong_password(self, app_ctx):
        """check_password returns False for an incorrect plaintext password."""
        user = User.create("dave", "dave@gym.com", "RightPass1")

        assert user.check_password("WrongPass1") is False


class TestUserRetrieval:
    def test_get_by_id_returns_user(self, app_ctx):
        """get_by_id returns the correct User for an existing id."""
        created = User.create("eve", "eve@gym.com", "EvePwd1!")
        fetched = User.get_by_id(created.id)

        assert fetched is not None
        assert fetched.id == created.id
        assert fetched.username == "eve"
        assert fetched.email == "eve@gym.com"

    def test_get_by_username_returns_user(self, app_ctx):
        """get_by_username returns the correct User for an existing username."""
        User.create("frank", "frank@gym.com", "FrankPwd1!")
        fetched = User.get_by_username("frank")

        assert fetched is not None
        assert fetched.username == "frank"
        assert fetched.email == "frank@gym.com"

    def test_get_by_username_nonexistent_returns_none(self, app_ctx):
        """get_by_username returns None when username does not exist."""
        result = User.get_by_username("ghost_user_that_does_not_exist")

        assert result is None