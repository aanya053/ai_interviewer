"""PDF validation, input checks, and small SQLite persistence helpers."""

import json
import os
import re
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Any, Iterator

from pypdf import PdfReader


class ResumeValidationError(ValueError):
    """Raised when an uploaded file does not meet the resume requirements."""


class ResumeExtractionError(ValueError):
    """Raised when a PDF cannot be read as useful text."""


def validate_candidate_details(name: str, role: str) -> tuple[str, str]:
    """Trim and validate candidate name and target role."""
    clean_name = name.strip()
    clean_role = role.strip()
    if not clean_name:
        raise ValueError("Enter your full name.")
    if len(clean_name) > 120:
        raise ValueError("Your name must be 120 characters or fewer.")
    if not clean_role:
        raise ValueError("Enter the job role you are applying for.")
    if len(clean_role) > 160:
        raise ValueError("The job role must be 160 characters or fewer.")
    return clean_name, clean_role


def validate_pdf_upload(filename: str, content: bytes, max_size_mb: int) -> None:
    """Validate PDF filename, signature, non-empty body, and configured size."""
    if Path(filename).suffix.lower() != ".pdf":
        raise ResumeValidationError("Upload a PDF file.")
    if not content:
        raise ResumeValidationError("The selected PDF is empty.")
    if max_size_mb < 1:
        raise ValueError("MAX_RESUME_SIZE_MB must be a positive whole number.")
    if len(content) > max_size_mb * 1024 * 1024:
        raise ResumeValidationError(
            f"The PDF is larger than the configured {max_size_mb} MB limit."
        )
    if not content.startswith(b"%PDF-"):
        raise ResumeValidationError("The file does not have a valid PDF signature.")


def extract_pdf_text(content: bytes, max_characters: int = 12000) -> str:
    """Extract normalized text from an unlocked, text-based PDF."""
    if not content.startswith(b"%PDF-"):
        raise ResumeValidationError("The file does not have a valid PDF signature.")
    try:
        reader = PdfReader(BytesIO(content), strict=False)
        if reader.is_encrypted and not reader.decrypt(""):
            raise ResumeExtractionError(
                "This PDF is password-protected. Upload an unlocked PDF."
            )
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except ResumeExtractionError:
        raise
    except Exception as exc:
        raise ResumeExtractionError(
            "The PDF is unreadable or damaged. Try exporting it again as a PDF."
        ) from exc

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) < 80:
        raise ResumeExtractionError(
            "Not enough selectable text was found. Scanned/image-only PDFs are not supported yet."
        )
    return text[:max_characters]


def local_resume_profile() -> dict[str, Any]:
    """An honest empty profile for use when AI analysis cannot run."""
    return {
        "summary": "Text was extracted. Add a Groq API key to generate a structured profile.",
        "skills": [],
        "projects": [],
        "experience": [],
        "education": [],
    }


def _database_path(database_url: str | None = None) -> Path:
    url = (database_url or os.getenv(
        "DATABASE_URL", "sqlite:///./interview_platform.db"
    )).strip()
    prefix = "sqlite:///"
    if not url.startswith(prefix):
        raise ValueError(
            "This Streamlit version supports SQLite DATABASE_URL values only."
        )
    raw_path = url[len(prefix):]
    if not raw_path or raw_path == ":memory:":
        raise ValueError("DATABASE_URL must point to a persistent SQLite file.")
    path = Path(raw_path)
    if not path.is_absolute():
        path = Path.cwd() / path
    return path.resolve()


def _connect(database_url: str | None = None) -> sqlite3.Connection:
    path = _database_path(database_url)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def database_connection(database_url: str | None = None) -> Iterator[sqlite3.Connection]:
    connection = _connect(database_url)
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database(database_url: str | None = None) -> None:
    """Create the Streamlit record table without changing legacy project tables."""
    with database_connection(database_url) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS streamlit_interview_records (
                id TEXT PRIMARY KEY,
                owner_id TEXT,
                candidate_name TEXT NOT NULL,
                target_role TEXT NOT NULL,
                interview_mode TEXT NOT NULL,
                interview_focus TEXT NOT NULL,
                resume_profile_json TEXT NOT NULL,
                resume_text TEXT NOT NULL,
                questions_json TEXT NOT NULL,
                answers_json TEXT NOT NULL,
                pending_followup TEXT,
                question_index INTEGER NOT NULL,
                status TEXT NOT NULL,
                scorecard_json TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


def save_interview_record(
    record: dict[str, Any],
    database_url: str | None = None,
    owner_id: str | None = None,
) -> None:
    """Insert or update one interview while leaving existing tables untouched."""
    now = datetime.now(timezone.utc).isoformat()
    created_at = record.get("created_at") or now
    with database_connection(database_url) as connection:
        cursor = connection.execute(
            """
            INSERT INTO streamlit_interview_records (
                id, owner_id, candidate_name, target_role, interview_mode, interview_focus,
                resume_profile_json, resume_text, questions_json, answers_json,
                pending_followup, question_index, status, scorecard_json,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                candidate_name=excluded.candidate_name,
                target_role=excluded.target_role,
                interview_mode=excluded.interview_mode,
                interview_focus=excluded.interview_focus,
                resume_profile_json=excluded.resume_profile_json,
                resume_text=excluded.resume_text,
                questions_json=excluded.questions_json,
                answers_json=excluded.answers_json,
                pending_followup=excluded.pending_followup,
                question_index=excluded.question_index,
                status=excluded.status,
                scorecard_json=excluded.scorecard_json,
                updated_at=excluded.updated_at
            WHERE streamlit_interview_records.owner_id IS excluded.owner_id
            """,
            (
                record.get("id") or str(uuid.uuid4()),
                owner_id,
                record["candidate_name"],
                record["target_role"],
                record.get("interview_mode", "text"),
                record.get("interview_focus", "mixed"),
                json.dumps(record.get("resume_profile", {}), ensure_ascii=False),
                record.get("resume_text", ""),
                json.dumps(record.get("questions", []), ensure_ascii=False),
                json.dumps(record.get("answers", []), ensure_ascii=False),
                record.get("pending_followup"),
                int(record.get("question_index", 0)),
                record.get("status", "in_progress"),
                (
                    json.dumps(record["scorecard"], ensure_ascii=False)
                    if record.get("scorecard") is not None
                    else None
                ),
                created_at,
                now,
            ),
        )
        if cursor.rowcount == 0:
            raise ValueError("The interview record does not belong to this account.")


def list_interview_records(
    database_url: str | None = None,
    limit: int = 10,
    owner_id: str | None = None,
) -> list[dict[str, Any]]:
    """Return the most recently updated Streamlit interview records."""
    bounded_limit = max(1, min(int(limit), 50))
    with database_connection(database_url) as connection:
        if owner_id is None:
            rows = connection.execute(
                """
                SELECT * FROM streamlit_interview_records
                WHERE owner_id IS NULL
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (bounded_limit,),
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT * FROM streamlit_interview_records
                WHERE owner_id = ?
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (owner_id, bounded_limit),
            ).fetchall()
    records = []
    for row in rows:
        record = dict(row)
        record["resume_profile"] = json.loads(record.pop("resume_profile_json"))
        record["questions"] = json.loads(record.pop("questions_json"))
        record["answers"] = json.loads(record.pop("answers_json"))
        scorecard_json = record.pop("scorecard_json")
        record["scorecard"] = json.loads(scorecard_json) if scorecard_json else None
        records.append(record)
    return records
