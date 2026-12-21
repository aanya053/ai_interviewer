from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_resume_review_state_skips_to_interview_mode(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "")
    app = AppTest.from_file(str(APP_PATH))
    app.session_state["auth_mode"] = "demo"
    app.session_state["auth_owner_id"] = "demo:app-flow-test"
    app.session_state["show_landing"] = False
    app.run()
    app.session_state["step"] = "resume_review"
    app.session_state["candidate_name"] = "Test Candidate"
    app.session_state["target_role"] = "Software Engineer"
    app.session_state["resume_profile"] = {"skills": ["Python"]}

    app.run()

    assert any(heading.value == "3 · Choose interview mode" for heading in app.header)
    assert not app.text_area
    assert app.session_state["resume_profile"]["skills"] == ["Python"]
