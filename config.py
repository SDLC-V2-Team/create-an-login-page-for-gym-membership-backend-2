"""Application configuration.

Reads settings from environment variables (loaded from a .env file when
present). Provides separate config classes for development, testing and
production so the Flask app factory can pick the right one.
"""
import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration shared by all environments."""

    # Used by Flask to sign session cookies (ADR-004).
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")

    # SQLite file path (ADR-002). File-based persistence survives restart.
    DATABASE = os.environ.get(
        "DATABASE", os.path.join(basedir, "instance", "gym.db")
    )

    # Signed cookie session settings (ADR-004).
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)

    # bcrypt cost factor (ADR-003). Higher = slower = more brute-force resistant.
    BCRYPT_ROUNDS = int(os.environ.get("BCRYPT_ROUNDS", "12"))


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    DATABASE = os.path.join(basedir, "instance", "test_gym.db")
    BCRYPT_ROUNDS = 4  # Faster hashing keeps the test suite snappy.


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True  # Require HTTPS for the session cookie.


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
