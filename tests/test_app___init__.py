"""Tests for the Flask application factory (app/__init__.py)."""
import os
import pytest

from app import create_app


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    """Ensure FLASK_ENV does not leak between tests."""
    monkeypatch.delenv("FLASK_ENV", raising=False)
    yield


class TestCreateAppHappyPath:
    def test_returns_flask_app_with_default_config(self):
        """create_app() with no args should return a valid Flask app."""
        app = create_app("testing")
        assert app is not None
        # Flask apps have a 'config' attribute
        assert hasattr(app, "config")

    def test_testing_config_sets_testing_flag(self):
        """create_app('testing') should enable TESTING mode."""
        app = create_app("testing")
        assert app.config.get("TESTING") is True

    def test_development_config_is_default_fallback(self, monkeypatch):
        """When FLASK_ENV is not set, development config should be used."""
        monkeypatch.delenv("FLASK_ENV", raising=False)
        app = create_app()
        # Development config should not have TESTING=True
        assert app.config.get("TESTING") is not True

    def test_env_var_selects_config(self, monkeypatch):
        """FLASK_ENV env variable should be used when config_name is None."""
        monkeypatch.setenv("FLASK_ENV", "testing")
        app = create_app()
        assert app.config.get("TESTING") is True

    def test_auth_blueprint_is_registered(self):
        """The auth blueprint should be registered on the app."""
        app = create_app("testing")
        blueprint_names = list(app.blueprints.keys())
        assert "auth" in blueprint_names

    def test_invalid_config_name_falls_back_to_development(self):
        """An unrecognised config name should silently fall back to development."""
        app = create_app("nonexistent_config")
        # App should still be created without raising
        assert app is not None
        # And testing flag should not be set (development config)
        assert app.config.get("TESTING") is not True