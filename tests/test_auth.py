import sqlite3

import pytest

import auth
from auth import (
    AccountAlreadyExistsError,
    authenticate_user,
    create_account,
    create_demo_owner_id,
    initialize_auth_storage,
)
from utils import initialize_database, list_interview_records, save_interview_record


def _record(record_id, candidate_name):
    return {
        "id": record_id,
        "candidate_name": candidate_name,
        "target_role": "Engineer",
        "interview_mode": "Text interview",
        "interview_focus": "mixed",
        "resume_profile": {},
        "resume_text": "",
        "questions": [],
        "answers": [],
        "pending_followup": None,
        "question_index": 0,
        "status": "in_progress",
        "scorecard": None,
    }


def test_accounts_authenticate_and_interview_records_are_isolated(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(auth, "PASSWORD_ITERATIONS", 1_000)
    database_url = f"sqlite:///{(tmp_path / 'accounts.db').as_posix()}"
    initialize_database(database_url)

    save_interview_record(_record("legacy", "Legacy candidate"), database_url)
    initialize_auth_storage(database_url)

    first_user = create_account(
        "First.User@example.com",
        "a long first password",
        database_url,
    )
    second_user = create_account(
        "second.user@example.com",
        "a long second password",
        database_url,
    )

    assert authenticate_user(
        "FIRST.USER@EXAMPLE.COM",
        "a long first password",
        database_url,
    ) == first_user
    assert (
        authenticate_user(
            "first.user@example.com",
            "not the right password",
            database_url,
        )
        is None
    )
    with pytest.raises(AccountAlreadyExistsError):
        create_account(
            "FIRST.USER@example.com",
            "a different long password",
            database_url,
        )

    save_interview_record(
        _record("first-record", "First account"),
        database_url,
        owner_id=first_user.owner_id,
    )
    save_interview_record(
        _record("second-record", "Second account"),
        database_url,
        owner_id=second_user.owner_id,
    )
    demo_owner_id = create_demo_owner_id()
    save_interview_record(
        _record("demo-record", "Demo candidate"),
        database_url,
        owner_id=demo_owner_id,
    )

    first_records = list_interview_records(
        database_url,
        owner_id=first_user.owner_id,
    )
    second_records = list_interview_records(
        database_url,
        owner_id=second_user.owner_id,
    )
    demo_records = list_interview_records(database_url, owner_id=demo_owner_id)

    assert {record["id"] for record in first_records} == {"legacy", "first-record"}
    assert {record["id"] for record in second_records} == {"second-record"}
    assert {record["id"] for record in demo_records} == {"demo-record"}
    assert list_interview_records(database_url) == []


def test_saving_another_accounts_record_id_does_not_transfer_ownership(tmp_path):
    database_url = f"sqlite:///{(tmp_path / 'owners.db').as_posix()}"
    initialize_auth_storage(database_url)
    save_interview_record(
        _record("owned-record", "First owner"),
        database_url,
        owner_id="user:1",
    )
    save_interview_record(
        _record("owned-record", "Updated by first owner"),
        database_url,
        owner_id="user:1",
    )

    with pytest.raises(ValueError, match="does not belong"):
        save_interview_record(
            _record("owned-record", "Other owner"),
            database_url,
            owner_id="user:2",
        )

    records = list_interview_records(database_url, owner_id="user:1")
    assert len(records) == 1
    assert records[0]["candidate_name"] == "Updated by first owner"


def test_initialization_migrates_legacy_records_to_the_first_account(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(auth, "PASSWORD_ITERATIONS", 1_000)
    database_path = tmp_path / "legacy.db"
    database_url = f"sqlite:///{database_path.as_posix()}"
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE streamlit_interview_records (
                id TEXT PRIMARY KEY,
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
        connection.execute(
            """
            INSERT INTO streamlit_interview_records VALUES (
                'legacy-record', 'Legacy candidate', 'Engineer',
                'Text interview', 'mixed', '{}', '', '[]', '[]',
                NULL, 0, 'in_progress', NULL, '2025-01-01T00:00:00+00:00',
                '2025-01-01T00:00:00+00:00'
            )
            """
        )

    initialize_auth_storage(database_url)
    first_user = create_account(
        "first@example.com",
        "a sufficiently long password",
        database_url,
    )

    records = list_interview_records(database_url, owner_id=first_user.owner_id)
    assert [record["id"] for record in records] == ["legacy-record"]
