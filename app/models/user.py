"""User model and data-access helpers (ADR-002 + ADR-003).

Encapsulates user persistence in SQLite and password hashing/verification
using bcrypt.
"""
import sqlite3

import bcrypt
from flask import current_app

from app.db import get_db


class User:
    """Represents a gym member account."""

    def __init__(self, id, username, email, password_hash, created_at=None):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at

    # ------------------------------------------------------------------
    # Password helpers (ADR-003)
    # ------------------------------------------------------------------
    @staticmethod
    def hash_password(plaintext):
        """Hash a plaintext password with bcrypt using the configured cost."""
        rounds = current_app.config.get("BCRYPT_ROUNDS", 12)
        salt = bcrypt.gensalt(rounds=rounds)
        return bcrypt.hashpw(plaintext.encode("utf-8"), salt).decode("utf-8")

    def check_password(self, plaintext):
        """Verify a plaintext password against the stored bcrypt hash."""
        return bcrypt.checkpw(
            plaintext.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    @classmethod
    def create(cls, username, email, password):
        """Insert a new user. Raises ValueError on duplicate username/email."""
        db = get_db()
        password_hash = cls.hash_password(password)
        try:
            cursor = db.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, password_hash),
            )
            db.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError("Username or email already exists.") from exc
        return cls.get_by_id(cursor.lastrowid)

    @classmethod
    def _from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            username=row["username"],
            email=row["email"],
            password_hash=row["password_hash"],
            created_at=row["created_at"],
        )

    @classmethod
    def get_by_id(cls, user_id):
        row = get_db().execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        return cls._from_row(row)

    @classmethod
    def get_by_username(cls, username):
        row = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        return cls._from_row(row)
