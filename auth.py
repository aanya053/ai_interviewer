"""Local account authentication and per-session ownership identifiers."""

import hashlib
import hmac
import re
import secrets
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone

from utils import database_connection, initialize_database


PASSWORD_ITERATIONS = 600_000
MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 128
_EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
_DUMMY_SALT = hashlib.sha256(b"InterviewAI unknown-account salt").digest()


@dataclass(frozen=True)
class AuthUser:
    user_id: int
    email: str

    @property
    def owner_id(self) -> str:
        return f"user:{self.user_id}"


class AccountAlreadyExistsError(ValueError):
    """Raised when a normalized email address already has an account."""


def _normalize_email(email: str) -> str:
    if not isinstance(email, str):
        raise ValueError("Enter a valid email address.")
    normalized = email.strip().casefold()
    if (
        len(normalized) > 254
        or not _EMAIL_PATTERN.fullmatch(normalized)
    ):
        raise ValueError("Enter a valid email address.")
    return normalized


def _password_digest(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
        dklen=32,
    )


def _validate_password(password: str) -> None:
    if not isinstance(password, str):
        raise ValueError("Enter a password.")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"Use a password with at least {MIN_PASSWORD_LENGTH} characters."
        )
    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(
            f"Passwords must be {MAX_PASSWORD_LENGTH} characters or fewer."
        )


def initialize_auth_storage(database_url: str | None = None) -> None:
    """Create auth storage and add ownership to existing interview records."""
    initialize_database(database_url)
    with database_connection(database_url) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS streamlit_auth_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                password_iterations INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(streamlit_interview_records)"
            )
        }
        if "owner_id" not in columns:
            connection.execute(
                "ALTER TABLE streamlit_interview_records ADD COLUMN owner_id TEXT"
            )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_interview_records_owner_updated
            ON streamlit_interview_records(owner_id, updated_at DESC)
            """
        )


def create_account(
    email: str,
    password: str,
    database_url: str | None = None,
) -> AuthUser:
    """Create an account and assign pre-authentication records to the first user."""
    normalized_email = _normalize_email(email)
    _validate_password(password)
    initialize_auth_storage(database_url)

    salt = secrets.token_bytes(16)
    password_hash = _password_digest(password, salt, PASSWORD_ITERATIONS)
    created_at = datetime.now(timezone.utc).isoformat()
    try:
        with database_connection(database_url) as connection:
            has_existing_users = connection.execute(
                "SELECT 1 FROM streamlit_auth_users LIMIT 1"
            ).fetchone() is not None
            cursor = connection.execute(
                """
                INSERT INTO streamlit_auth_users (
                    email, password_salt, password_hash,
                    password_iterations, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    normalized_email,
                    salt,
                    password_hash,
                    PASSWORD_ITERATIONS,
                    created_at,
                ),
            )
            user_id = int(cursor.lastrowid)
            if not has_existing_users:
                connection.execute(
                    """
                    UPDATE streamlit_interview_records
                    SET owner_id = ?
                    WHERE owner_id IS NULL
                    """,
                    (f"user:{user_id}",),
                )
    except sqlite3.IntegrityError as exc:
        raise AccountAlreadyExistsError(
            "An account with that email already exists. Sign in instead."
        ) from exc

    return AuthUser(user_id=user_id, email=normalized_email)


def authenticate_user(
    email: str,
    password: str,
    database_url: str | None = None,
) -> AuthUser | None:
    """Return a user only when the normalized email and password match."""
    try:
        normalized_email = _normalize_email(email)
    except ValueError:
        normalized_email = ""

    password_value = password if isinstance(password, str) else ""
    if len(password_value) > MAX_PASSWORD_LENGTH:
        return None

    initialize_auth_storage(database_url)
    with database_connection(database_url) as connection:
        row = connection.execute(
            """
            SELECT id, email, password_salt, password_hash, password_iterations
            FROM streamlit_auth_users
            WHERE email = ?
            """,
            (normalized_email,),
        ).fetchone()

    if row is None:
        _password_digest(password_value, _DUMMY_SALT, PASSWORD_ITERATIONS)
        return None

    candidate_hash = _password_digest(
        password_value,
        row["password_salt"],
        int(row["password_iterations"]),
    )
    if not hmac.compare_digest(candidate_hash, row["password_hash"]):
        return None
    return AuthUser(user_id=int(row["id"]), email=row["email"])


def create_demo_owner_id() -> str:
    """Create an unguessable owner scope for one temporary demo session."""
    return f"demo:{secrets.token_urlsafe(24)}"
