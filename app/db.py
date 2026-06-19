"""SQLite database access layer (ADR-002).

Uses Python's stdlib sqlite3 with Flask's per-request connection pattern via
`g`. Exposes a `flask init-db` CLI command to create the schema.
"""
import sqlite3

import click
from flask import current_app, g


def get_db():
    """Return a SQLite connection scoped to the current request."""
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(exception=None):
    """Close the request-scoped connection if it was opened."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the database schema from schema.sql."""
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))


@click.command("init-db")
def init_db_command():
    """CLI: flask init-db -> initialise the SQLite schema."""
    init_db()
    click.echo("Initialised the database.")


def init_app(app):
    """Register database hooks and CLI commands with the Flask app."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
