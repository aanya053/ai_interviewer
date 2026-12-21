"""Streamlit entry point for the AI Interview practice application."""

import copy
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from ai_helpers import (
    AIConfigurationError,
    AIServiceError,
    analyze_resume,
    evaluate_answer,
    fallback_interview_questions,
    final_interview_evaluation,
    generate_follow_up_question,
    generate_interview_questions,
    local_answer_evaluation,
    local_final_evaluation,
)
from auth import AuthUser, create_demo_owner_id, initialize_auth_storage
from avatar import render_video_unavailable
from auth_pages import render_login_page, render_signup_page
from landing_page import render_landing_page
from utils import (
    ResumeExtractionError,
    ResumeValidationError,
    extract_pdf_text,
    list_interview_records,
    local_resume_profile,
    save_interview_record,
    validate_candidate_details,
    validate_pdf_upload,
)


ROOT = Path(__file__).resolve().parent
# Let the project .env fill stale empty values without overriding non-empty settings.
if not os.getenv("BEYOND_PRESENCE_BASE_URL", "").strip():
    os.environ.pop("BEYOND_PRESENCE_BASE_URL", None)
load_dotenv(ROOT / ".env")

st.set_page_config(
    page_title="InterviewAI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


DEFAULT_STATE: dict[str, Any] = {
    "show_landing": True,
    "step": "details",
    "candidate_name": "",
    "target_role": "",
    "resume_filename": "",
    "resume_text": "",
    "resume_profile": {},
    "interview_mode": "Text interview",
    "interview_focus": "mixed",
    "interview_id": "",
    "created_at": "",
    "questions": [],
    "question_index": 0,
    "answers": [],
    "pending_followup": None,
    "is_paused": False,
    "scorecard": None,
    "notices": [],
}


def _initialize_auth_session_state() -> None:
    initial_auth_state = {
        "auth_page": "landing",
        "auth_mode": None,
        "auth_user_id": None,
        "auth_email": None,
        "auth_owner_id": None,
    }
    for key, value in initial_auth_state.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _is_authenticated() -> bool:
    return (
        st.session_state.get("auth_mode") in {"account", "demo"}
        and bool(st.session_state.get("auth_owner_id"))
    )


def _set_authenticated_user(user: AuthUser) -> None:
    st.session_state.update(
        {
            "auth_mode": "account",
            "auth_user_id": user.user_id,
            "auth_email": user.email,
            "auth_owner_id": user.owner_id,
            "auth_page": "landing",
            "show_landing": False,
        }
    )


def _clear_interview_state() -> None:
    next_upload_key = st.session_state.get("upload_widget_key", 0) + 1
    for key, value in DEFAULT_STATE.items():
        st.session_state[key] = copy.deepcopy(value)
    st.session_state["show_landing"] = False
    st.session_state["upload_widget_key"] = next_upload_key
    st.session_state.pop("mode_choice", None)
    st.session_state.pop("focus_choice", None)
    st.session_state.pop("saved_interview_selection", None)


def _start_demo_session() -> None:
    _clear_interview_state()
    st.session_state.update(
        {
            "auth_mode": "demo",
            "auth_user_id": None,
            "auth_email": None,
            "auth_owner_id": create_demo_owner_id(),
            "auth_page": "landing",
            "show_landing": False,
        }
    )


def _sign_out() -> None:
    _clear_interview_state()
    st.session_state.update(
        {
            "auth_mode": None,
            "auth_user_id": None,
            "auth_email": None,
            "auth_owner_id": None,
            "auth_page": "landing",
            "show_landing": True,
        }
    )
    st.rerun()


def _handle_landing_action(action: str | None) -> None:
    if action is None:
        return
    if action == "demo":
        _start_demo_session()
    elif action == "dashboard":
        if _is_authenticated():
            st.session_state["show_landing"] = False
        else:
            st.session_state["auth_page"] = "login"
    elif action in {"login", "signup"}:
        st.session_state["auth_page"] = action
    st.rerun()


def _handle_auth_action(action: str | None, user: AuthUser | None) -> None:
    if action is None:
        return
    if action == "authenticated" and user is not None:
        _set_authenticated_user(user)
    elif action == "demo":
        _start_demo_session()
    elif action in {"landing", "login", "signup"}:
        st.session_state["auth_page"] = action
    st.rerun()


def _initialize_session_state() -> None:
    for key, value in DEFAULT_STATE.items():
        if key not in st.session_state:
            st.session_state[key] = copy.deepcopy(value)


def _max_resume_size_mb() -> int:
    raw_value = os.getenv("MAX_RESUME_SIZE_MB", "5").strip()
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError("MAX_RESUME_SIZE_MB must be a positive whole number.") from exc
    if value < 1:
        raise ValueError("MAX_RESUME_SIZE_MB must be a positive whole number.")
    return value


def _display_configuration() -> None:
    st.title("InterviewAI")
    st.caption("A private, resume-grounded space to practise your next interview.")


def _record_from_state(status: str | None = None) -> dict[str, Any]:
    state = st.session_state
    return {
        "id": state["interview_id"],
        "candidate_name": state["candidate_name"],
        "target_role": state["target_role"],
        "interview_mode": state["interview_mode"],
        "interview_focus": state["interview_focus"],
        "resume_profile": state["resume_profile"],
        "resume_text": state["resume_text"],
        "questions": state["questions"],
        "answers": state["answers"],
        "pending_followup": state["pending_followup"],
        "question_index": state["question_index"],
        "status": status
        or (
            "completed"
            if state["scorecard"]
            else ("paused" if state["is_paused"] else "in_progress")
        ),
        "scorecard": state["scorecard"],
        "created_at": state["created_at"],
    }


def _save_current_record(status: str | None = None) -> bool:
    if not st.session_state.get("interview_id"):
        return True
    owner_id = st.session_state.get("auth_owner_id")
    if not owner_id:
        st.error("Sign in or start a demo session before saving interview data.")
        return False
    try:
        save_interview_record(_record_from_state(status), owner_id=owner_id)
    except (OSError, sqlite3.Error, TypeError, ValueError):
        st.error(
            "The interview is still in this browser session, but SQLite could not "
            "save the latest change. Keep this page open and check DATABASE_URL "
            "and write permissions before leaving."
        )
        return False
    return True


def _restore_record(record: dict[str, Any]) -> None:
    st.session_state.update(
        {
            "step": "scorecard" if record.get("scorecard") else "interview",
            "candidate_name": record["candidate_name"],
            "target_role": record["target_role"],
            "resume_filename": "Previously processed resume",
            "resume_text": record.get("resume_text", ""),
            "resume_profile": record.get("resume_profile", {}),
            "interview_mode": record.get("interview_mode", "Text interview"),
            "interview_focus": record.get("interview_focus", "mixed"),
            "interview_id": record["id"],
            "created_at": record.get("created_at", ""),
            "questions": record.get("questions", []),
            "question_index": record.get("question_index", 0),
            "answers": record.get("answers", []),
            "pending_followup": record.get("pending_followup"),
            "is_paused": record.get("status") == "paused",
            "scorecard": record.get("scorecard"),
            "notices": [],
        }
    )
    st.rerun()


def _reset_interview() -> None:
    _clear_interview_state()
    st.rerun()


def _render_sidebar() -> None:
    with st.sidebar:
        st.markdown("### Your practice")
        if st.session_state["auth_mode"] == "demo":
            st.caption("Demo mode · interview records are isolated to this session.")
            sign_out_label = "Exit demo"
        else:
            st.caption(f"Signed in as {st.session_state['auth_email']}")
            sign_out_label = "Sign out"

        if st.button(sign_out_label, use_container_width=True):
            _sign_out()

        st.caption(
            "Text interview data is stored in the configured local SQLite database. "
            "When Groq is enabled, resume text and interview responses are sent to "
            "Groq for the requested AI analysis."
        )
        if st.button("InterviewAI home", use_container_width=True):
            st.session_state["show_landing"] = True
            st.rerun()

        if st.button("＋ Start a new interview", use_container_width=True):
            _reset_interview()

        try:
            records = list_interview_records(
                limit=10,
                owner_id=st.session_state["auth_owner_id"],
            )
        except (OSError, sqlite3.Error, ValueError):
            st.warning("Saved interview history is temporarily unavailable.")
            records = []

        if records:
            st.divider()
            st.markdown("#### Saved interviews")
            labels = {
                (
                    f"{record['candidate_name']} · {record['target_role']} · "
                    f"{record['updated_at'][:16].replace('T', ' ')} · {record['id'][:6]}"
                ): record
                for record in records
            }
            selected_label = st.selectbox(
                "Choose a saved interview",
                options=list(labels),
                label_visibility="collapsed",
                key="saved_interview_selection",
            )
            if st.button("Restore selected interview", use_container_width=True):
                _restore_record(labels[selected_label])

        st.divider()
        if os.getenv("GROQ_API_KEY", "").strip():
            st.success("Groq AI features are configured.")
        else:
            st.info(
                "Groq is not configured. You can still practise with local "
                "questions and clearly labelled heuristic feedback."
            )


def _start_text_interview() -> None:
    state = st.session_state
    state["interview_mode"] = "Text interview"
    state["notices"] = []
    try:
        state["questions"] = generate_interview_questions(
            role=state["target_role"],
            focus=state["interview_focus"],
            resume_profile=state["resume_profile"],
            question_count=8,
        )
        state["notices"].append("Interview questions were generated with Groq.")
    except AIConfigurationError:
        state["questions"] = fallback_interview_questions(
            state["target_role"], state["interview_focus"], state["resume_profile"]
        )
        state["notices"].append(
            "Groq is not configured. These are local practice questions, not AI-generated."
        )
    except AIServiceError:
        state["questions"] = fallback_interview_questions(
            state["target_role"], state["interview_focus"], state["resume_profile"]
        )
        state["notices"].append(
            "Groq could not generate a plan. Local practice questions are being used instead."
        )

    state["interview_id"] = str(uuid.uuid4())
    state["created_at"] = datetime.now(timezone.utc).isoformat()
    state["question_index"] = 0
    state["answers"] = []
    state["pending_followup"] = None
    state["is_paused"] = False
    state["scorecard"] = None
    state["step"] = "interview"
    _save_current_record("in_progress")
    st.rerun()


def _render_details_step() -> None:
    st.header("1 · Your details")
    st.write("Tell us which role you want to practise for.")
    with st.form("candidate_details"):
        name = st.text_input("Full name", max_chars=120)
        role = st.text_input("Target job role", max_chars=160)
        submitted = st.form_submit_button("Continue to resume", type="primary")
    if submitted:
        try:
            clean_name, clean_role = validate_candidate_details(name, role)
        except ValueError as exc:
            st.error(str(exc))
            return
        st.session_state["candidate_name"] = clean_name
        st.session_state["target_role"] = clean_role
        st.session_state["step"] = "resume"
        st.rerun()


def _render_resume_step() -> None:
    st.header("2 · Upload your resume")
    try:
        size_limit = _max_resume_size_mb()
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    st.write(f"Upload a text-based PDF (maximum {size_limit} MB).")
    st.caption(
        "The original PDF is processed locally by this app and is not retained. "
        "If Groq is configured, extracted resume text is sent to Groq for profile analysis."
    )
    upload_key = st.session_state.setdefault("upload_widget_key", 0)
    uploaded_file = st.file_uploader(
        "Resume PDF",
        type=["pdf"],
        key=f"resume_upload_{upload_key}",
    )
    if uploaded_file is None:
        return

    if st.button("Process resume", type="primary"):
        content = uploaded_file.getvalue()
        try:
            validate_pdf_upload(uploaded_file.name, content, size_limit)
            with st.spinner("Checking the PDF and extracting text..."):
                resume_text = extract_pdf_text(content)
        except (ResumeValidationError, ResumeExtractionError) as exc:
            st.error(str(exc))
            return

        try:
            with st.spinner("Creating a structured resume profile with Groq..."):
                profile = analyze_resume(resume_text)
        except AIConfigurationError:
            profile = local_resume_profile()
        except AIServiceError:
            profile = local_resume_profile()

        st.session_state["resume_filename"] = uploaded_file.name
        st.session_state["resume_text"] = resume_text
        st.session_state["resume_profile"] = profile
        st.session_state["step"] = "mode"
        st.rerun()


def _render_mode_step() -> None:
    st.header("3 · Choose interview mode")
    st.write(
        f"Preparing practice for **{st.session_state['target_role']}** "
        f"with **{st.session_state['candidate_name']}**."
    )
    mode = st.radio(
        "Interview mode",
        options=["Text interview", "Video interview"],
        horizontal=True,
        key="mode_choice",
    )
    focus = st.selectbox(
        "Question focus",
        options=["mixed", "technical", "behavioural"],
        format_func=lambda value: value.title(),
        key="focus_choice",
    )
    st.session_state["interview_mode"] = mode
    st.session_state["interview_focus"] = focus

    if mode == "Video interview":
        st.info(
            "Video mode uses the configured Beyond Presence Managed Agent. "
            "You will be able to start the embedded video interviewer on the next screen."
        )
        if st.button("Continue to video information", type="primary"):
            st.session_state["step"] = "video_unavailable"
            st.rerun()
    elif st.button("Prepare text interview", type="primary"):
        with st.spinner("Preparing your questions..."):
            _start_text_interview()


def _render_video_unavailable_step() -> None:
    st.header("4 · Video interview")
    render_video_unavailable()
    col_back, col_text = st.columns(2)
    with col_back:
        if st.button("Back to interview modes"):
            st.session_state["step"] = "mode"
            st.rerun()
    with col_text:
        if st.button("Continue with text interview", type="primary"):
            with st.spinner("Preparing your questions..."):
                _start_text_interview()


def _current_question() -> tuple[str, str, bool] | None:
    state = st.session_state
    if state["pending_followup"]:
        return "follow-up", state["pending_followup"], True
    index = state["question_index"]
    if index >= len(state["questions"]):
        return None
    item = state["questions"][index]
    return item.get("category", "interview"), item["question"], False


def _submit_answer(answer: str, question: str, is_followup: bool) -> None:
    clean_answer = answer.strip()
    if not clean_answer:
        st.error("Enter an answer before submitting.")
        return

    state = st.session_state
    try:
        with st.spinner("Reviewing your answer..."):
            evaluation = evaluate_answer(
                role=state["target_role"],
                question=question,
                answer=clean_answer,
                resume_profile=state["resume_profile"],
            )
        evaluation["evaluation_source"] = "Groq"
    except (AIConfigurationError, AIServiceError):
        evaluation = local_answer_evaluation(
            question=question,
            answer=clean_answer,
            role=state["target_role"],
        )

    state["answers"].append(
        {
            "question": question,
            "answer": clean_answer,
            "is_followup": is_followup,
            "evaluation": evaluation,
        }
    )

    if is_followup:
        state["pending_followup"] = None
        state["question_index"] += 1
    else:
        followup = None
        if evaluation.get("needs_follow_up"):
            try:
                followup = generate_follow_up_question(
                    role=state["target_role"],
                    question=question,
                    answer=clean_answer,
                    feedback=evaluation["feedback"],
                )
            except (AIConfigurationError, AIServiceError):
                if len(clean_answer.split()) < 35:
                    followup = (
                        "Could you add a specific example and explain what you personally did?"
                    )
        if followup:
            state["pending_followup"] = followup
        else:
            state["question_index"] += 1

    _save_current_record("in_progress")
    st.rerun()


def _render_interview_step() -> None:
    state = st.session_state
    st.header(f"4 · Text interview for {state['target_role']}")
    if state["is_paused"]:
        st.info("This interview is paused. Your answers are saved in SQLite.")
        if st.button("Resume interview", type="primary"):
            state["is_paused"] = False
            _save_current_record("in_progress")
            st.rerun()
    elif st.button("Pause interview"):
        state["is_paused"] = True
        _save_current_record("paused")
        st.rerun()

    if state["notices"]:
        for notice in state["notices"]:
            if "local" in notice.lower() or "could not" in notice.lower():
                st.warning(notice)
            else:
                st.caption(notice)

    total = max(1, len(state["questions"]))
    completed = min(state["question_index"], total)
    st.progress(completed / total, text=f"Main question {min(completed + 1, total)} of {total}")

    for item in state["answers"]:
        with st.chat_message("assistant"):
            st.markdown(f"**Question:** {item['question']}")
        with st.chat_message("user"):
            st.write(item["answer"])

    if not state["is_paused"]:
        current = _current_question()
        if current is None:
            st.success("You have answered all planned questions. You can finish now.")
        else:
            category, question, is_followup = current
            st.markdown(f"**{category.replace('_', ' ').title()}**")
            st.subheader(question)
            placeholder = (
                "Answer this follow-up question..."
                if is_followup
                else "Type your answer here. A specific example is helpful."
            )
            with st.form("interview_answer", clear_on_submit=True):
                answer = st.text_area(
                    "Your answer",
                    max_chars=6000,
                    height=160,
                    placeholder=placeholder,
                )
                submitted = st.form_submit_button("Submit answer", type="primary")
            if submitted:
                _submit_answer(answer, question, is_followup)

    if state["answers"] and not state["is_paused"]:
        if st.button("Finish interview and create scorecard", type="primary"):
            with st.spinner("Evaluating your submitted answers..."):
                try:
                    scorecard = final_interview_evaluation(
                        role=state["target_role"],
                        resume_profile=state["resume_profile"],
                        answers=state["answers"],
                    )
                    scorecard["evaluation_source"] = "Groq"
                    scorecard["evaluation_note"] = (
                        "AI practice feedback based on the answers you submitted. "
                        "This is not a hiring decision."
                    )
                except (AIConfigurationError, AIServiceError):
                    scorecard = local_final_evaluation(state["answers"])
                state["scorecard"] = scorecard
                state["step"] = "scorecard"
                _save_current_record("completed")
            st.rerun()


def _render_scorecard_step() -> None:
    scorecard = st.session_state.get("scorecard")
    if not scorecard:
        st.warning("There is no saved scorecard for this interview.")
        if st.button("Return to interview"):
            st.session_state["step"] = "interview"
            st.rerun()
        return

    st.header("5 · Your practice scorecard")
    source = scorecard.get("evaluation_source", "Unknown")
    if source == "Groq":
        st.caption(scorecard.get("evaluation_note", "AI-generated practice feedback."))
    else:
        st.warning(scorecard.get("evaluation_note", "Local heuristic feedback was used."))

    st.metric("Overall score", f"{scorecard['overall_score']} / 100")
    labels = [
        ("Technical knowledge", "technical_knowledge"),
        ("Communication", "communication"),
        ("Problem-solving", "problem_solving"),
        ("Answer relevance", "answer_relevance"),
    ]
    columns = st.columns(2)
    for index, (label, key) in enumerate(labels):
        with columns[index % 2]:
            st.metric(label, f"{scorecard.get(key, 0)} / 100")

    left, right = st.columns(2)
    with left:
        st.subheader("Strengths")
        for strength in scorecard.get("strengths", []):
            st.markdown(f"- {strength}")
    with right:
        st.subheader("Weaknesses")
        for weakness in scorecard.get("weaknesses", []):
            st.markdown(f"- {weakness}")

    st.subheader("Suggestions for improvement")
    for suggestion in scorecard.get("suggestions", []):
        st.markdown(f"- {suggestion}")

    st.subheader("Question-by-question feedback")
    for index, item in enumerate(scorecard.get("question_feedback", []), start=1):
        with st.expander(f"Question {index}: {item.get('score', 0)} / 100"):
            st.write(item.get("question", ""))
            st.write(item.get("feedback", ""))

    with st.expander("Review your submitted answers"):
        for item in st.session_state["answers"]:
            st.markdown(f"**Q:** {item['question']}")
            st.write(item["answer"])

    if st.button("Start a new interview", type="primary"):
        _reset_interview()


def main() -> None:
    _initialize_session_state()
    _initialize_auth_session_state()

    try:
        initialize_auth_storage()
    except (OSError, sqlite3.Error, ValueError):
        st.error(
            "Account storage is unavailable. Check that DATABASE_URL uses a "
            "writable sqlite:/// path."
        )
        st.stop()

    if not _is_authenticated():
        if st.session_state["auth_page"] == "landing":
            action = render_landing_page()
            _handle_landing_action(action)
            return
        if st.session_state["auth_page"] == "signup":
            action, user = render_signup_page()
        else:
            if st.session_state["auth_page"] != "login":
                st.session_state["auth_page"] = "landing"
                st.rerun()
            action, user = render_login_page()
        _handle_auth_action(action, user)
        return

    if st.session_state["show_landing"]:
        action = render_landing_page(show_auth_options=False)
        if action == "dashboard":
            st.session_state["show_landing"] = False
            st.rerun()
        return

    _render_sidebar()
    st.markdown(
        """
        <style>
        .st-key-dashboard_content {
            max-width: 736px;
            margin-left: auto;
            margin-right: auto;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.container(key="dashboard_content"):
        _display_configuration()

        steps = {
            "details": _render_details_step,
            "resume": _render_resume_step,
            # Send existing sessions past the removed resume-review screen.
            "resume_review": _render_mode_step,
            "mode": _render_mode_step,
            "video_unavailable": _render_video_unavailable_step,
            "interview": _render_interview_step,
            "scorecard": _render_scorecard_step,
        }
        renderer = steps.get(st.session_state["step"], _render_details_step)
        renderer()


if __name__ == "__main__":
    main()
