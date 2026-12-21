from utils import initialize_database, list_interview_records, save_interview_record


def test_interview_records_round_trip_in_sqlite(tmp_path):
    database_url = f"sqlite:///{(tmp_path / 'records.db').as_posix()}"
    initialize_database(database_url)
    record = {
        "id": "test-interview",
        "candidate_name": "Maya",
        "target_role": "Engineer",
        "interview_mode": "Text interview",
        "interview_focus": "mixed",
        "resume_profile": {"skills": ["Python"]},
        "resume_text": "Resume text",
        "questions": [{"id": "q1", "question": "Introduce yourself."}],
        "answers": [{"question": "Introduce yourself.", "answer": "I build software."}],
        "pending_followup": None,
        "question_index": 1,
        "status": "in_progress",
        "scorecard": None,
    }
    save_interview_record(record, database_url)

    restored = list_interview_records(database_url)[0]
    assert restored["id"] == "test-interview"
    assert restored["resume_profile"]["skills"] == ["Python"]
    assert restored["answers"][0]["answer"] == "I build software."
