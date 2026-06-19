import os
from datetime import timedelta

import pytest

from config import (
    Config,
    DevelopmentConfig,
    TestingConfig,
    ProductionConfig,
    config_by_name,
)


class TestConfigByName:
    def test_lookup_returns_correct_classes(self):
        assert config_by_name["development"] is DevelopmentConfig
        assert config_by_name["testing"] is TestingConfig
        assert config_by_name["production"] is ProductionConfig

    def test_missing_key_raises_key_error(self):
        with pytest.raises(KeyError):
            _ = config_by_name["staging"]


class TestBaseConfig:
    def test_default_secret_key(self):
        # Without an env override the fallback must be the documented default.
        env_secret = os.environ.get("SECRET_KEY", "change-me-in-production")
        assert Config.SECRET_KEY == env_secret

    def test_session_cookie_defaults(self):
        assert Config.SESSION_COOKIE_HTTPONLY is True
        assert Config.SESSION_COOKIE_SAMESITE == "Lax"
        assert Config.PERMANENT_SESSION_LIFETIME == timedelta(hours=2)

    def test_bcrypt_rounds_default(self):
        expected = int(os.environ.get("BCRYPT_ROUNDS", "12"))
        assert Config.BCRYPT_ROUNDS == expected

    def test_database_path_contains_gym_db(self):
        assert Config.DATABASE.endswith("gym.db")


class TestTestingConfig:
    def test_testing_flag_is_true(self):
        assert TestingConfig.TESTING is True

    def test_database_uses_test_file(self):
        assert "test_gym.db" in TestingConfig.DATABASE

    def test_bcrypt_rounds_reduced_for_speed(self):
        assert TestingConfig.BCRYPT_ROUNDS == 4
        assert TestingConfig.BCRYPT_ROUNDS < Config.BCRYPT_ROUNDS


class TestDevelopmentConfig:
    def test_debug_is_enabled(self):
        assert DevelopmentConfig.DEBUG is True

    def test_inherits_base_session_settings(self):
        assert DevelopmentConfig.SESSION_COOKIE_HTTPONLY is True
        assert DevelopmentConfig.SESSION_COOKIE_SAMESITE == "Lax"


class TestProductionConfig:
    def test_debug_is_disabled(self):
        assert ProductionConfig.DEBUG is False

    def test_session_cookie_secure_required(self):
        assert ProductionConfig.SESSION_COOKIE_SECURE is True

    def test_inherits_base_permanent_session_lifetime(self):
        assert ProductionConfig.PERMANENT_SESSION_LIFETIME == timedelta(hours=2)


class TestEnvOverride:
    def test_secret_key_env_override(self, monkeypatch):
        monkeypatch.setenv("SECRET_KEY", "super-secret-test-key")
        # Re-import to pick up the patched environment value at module level
        import importlib
        import config as cfg_module
        importlib.reload(cfg_module)
        assert cfg_module.Config.SECRET_KEY == "super-secret-test-key"
        # Restore original state
        importlib.reload(cfg_module)

    def test_bcrypt_rounds_env_override(self, monkeypatch):
        monkeypatch.setenv("BCRYPT_ROUNDS", "8")
        import importlib
        import config as cfg_module
        importlib.reload(cfg_module)
        assert cfg_module.Config.BCRYPT_ROUNDS == 8
        importlib.reload(cfg_module)