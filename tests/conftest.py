"""Pytest fixtures: an app + test client backed by a fresh SQLite DB."""
import os

import pytest

from app import create_app
from app.db import init_db


@pytest.fixture
def app():
    app = create_app("testing")

    # Start each test run with a clean schema.
    with app.app_context():
        init_db()

    yield app

    # Remove the test database file afterwards.
    db_path = app.config["DATABASE"]
    if os.path.exists(db_path):
        os.remove(db_path)


@pytest.fixture
def client(app):
    return app.test_client()
