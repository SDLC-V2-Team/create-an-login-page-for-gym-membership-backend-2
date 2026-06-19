"""Tests for app/db.py — SQLite connection management layer."""
import sqlite3
import os
import tempfile

import pytest
from flask import Flask, g
from unittest.mock import patch, MagicMock


# ---------------------------------------------------------------------------
# Helpers / fixtures
# ---------------------------------------------------------------------------

SCHEMA_SQL = b"""
CREATE TABLE IF NOT EXISTS member (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
);
"""


@pytest.fixture()
def app(tmp_path):
    """Create a minimal Flask app wired up with the db layer."""
    from app.db import init_app

    db_path = tmp_path / "test.db"
    schema_path = tmp_path / "schema.sql"
    schema_path.write_bytes(SCHEMA_SQL)

    application = Flask(__name__, instance_path=str(tmp_path))
    application.config.update(
        DATABASE=str(db_path),
        TESTING=True,
    )

    # Point open_resource to our temp schema file so init_db works.
    def _open_resource(path, mode="rb"):
        full = tmp_path / path
        return open(full, mode)

    application.open_resource = _open_resource

    init_app(application)
    return application


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_get_db_returns_sqlite_connection(app):
    """Happy path: get_db() returns a sqlite3.Connection inside a request ctx."""
    from app.db import get_db

    with app.app_context():
        db = get_db()
        assert db is not None
        assert isinstance(db, sqlite3.Connection)


def test_get_db_returns_same_connection_within_request(app):
    """Happy path: repeated calls to get_db() return the *same* connection."""
    from app.db import get_db

    with app.app_context():
        db1 = get_db()
        db2 = get_db()
        assert db1 is db2


def test_get_db_row_factory_is_sqlite_row(app):
    """Happy path: the connection's row_factory is sqlite3.Row."""
    from app.db import get_db

    with app.app_context():
        db = get_db()
        assert db.row_factory is sqlite3.Row


def test_close_db_closes_connection(app):
    """Happy path: close_db() closes the open connection."""
    from app.db import get_db, close_db

    with app.app_context():
        db = get_db()
        # Spy on the real close method
        original_close = db.close
        close_called = []

        def _close_spy():
            close_called.append(True)
            original_close()

        db.close = _close_spy
        close_db()
        assert close_called, "db.close() was not called by close_db()"


def test_close_db_without_open_connection(app):
    """Edge case: close_db() should not raise if no connection was opened."""
    from app.db import close_db

    with app.app_context():
        # g has no "db" key — close_db must handle this gracefully
        close_db()  # should not raise


def test_init_db_creates_schema(app):
    """Happy path: init_db() executes schema.sql so the member table exists."""
    from app.db import init_db, get_db

    with app.app_context():
        init_db()
        db = get_db()
        # Verify the member table was created
        cursor = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='member';"
        )
        row = cursor.fetchone()
        assert row is not None, "Expected 'member' table to be created by init_db()"


def test_init_app_registers_teardown_and_cli(app):
    """Happy path: init_app() registers close_db teardown and init-db CLI command."""
    from app.db import close_db

    # CLI command should be registered
    assert "init-db" in app.cli.commands

    # Teardown functions list should contain close_db
    teardown_funcs = app.teardown_appcontext_funcs
    assert close_db in teardown_funcs, "close_db was not registered as a teardown function"