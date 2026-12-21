import json
from types import SimpleNamespace

import groq
import pytest

import ai_helpers
from ai_helpers import (
    AIConfigurationError,
    fallback_interview_questions,
    analyze_resume,
    evaluate_answer,
    final_interview_evaluation,
    generate_follow_up_question,
    generate_interview_questions,
    local_answer_evaluation,
    local_final_evaluation,
)


def test_groq_feature_reports_missing_key_without_making_a_request(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(AIConfigurationError, match="GROQ_API_KEY"):
        final_interview_evaluation("Engineer", {}, [{"question": "Q", "answer": "A"}])


def test_fallback_questions_use_role_and_existing_resume_evidence():
    questions = fallback_interview_questions(
        "Data Analyst",
        "mixed",
        {"projects": ["Sales dashboard"]},
        question_count=4,
    )
    assert len(questions) == 4
    assert all(item["id"].startswith("q") for item in questions)
    assert any("Sales dashboard" in item["question"] for item in questions)
    assert all("Data Analyst" in item["question"] for item in questions if "role" in item["category"])


def test_local_evaluation_and_scorecard_are_based_on_submitted_answers():
    question = "Describe how you solved a technical problem."
    answer = "I tested each change because the first fix failed. The result was a reliable solution."
    evaluation = local_answer_evaluation(question, answer, "Software Engineer")
    assert 0 <= evaluation["answer_relevance"] <= 100
    assert evaluation["evaluation_source"] == "Local heuristic"

    scorecard = local_final_evaluation(
        [{"question": question, "answer": answer, "evaluation": evaluation}]
    )
    assert scorecard["overall_score"] >= 0
    assert scorecard["question_feedback"][0]["question"] == question
    assert "heuristic" in scorecard["evaluation_note"].lower()


def test_final_evaluation_requires_actual_answers():
    with pytest.raises(ValueError, match="At least one answer"):
        local_final_evaluation([])


def test_groq_helpers_use_structured_json_requests(monkeypatch):
    responses = [
        {
            "summary": "Candidate profile",
            "skills": ["Python"],
            "projects": ["Inventory tool"],
            "experience": [],
            "education": ["Computer science"],
        },
        {
            "questions": [
                {"category": "technical", "question": f"Question {index}"}
                for index in range(1, 5)
            ]
        },
        {
            "technical_knowledge": 70,
            "communication": 80,
            "problem_solving": 65,
            "answer_relevance": 75,
            "feedback": "Explain the result of your example.",
            "needs_follow_up": True,
        },
        {"should_follow_up": True, "question": "What result did you achieve?"},
        {
            "overall_score": 72,
            "technical_knowledge": 70,
            "communication": 80,
            "problem_solving": 65,
            "answer_relevance": 75,
            "strengths": ["Answered the question."],
            "weaknesses": ["The outcome was not clear."],
            "suggestions": ["State the result."],
            "question_feedback": [
                {
                    "question": "How did you solve it?",
                    "feedback": "Add the result.",
                    "score": 72,
                }
            ],
        },
    ]
    calls = []

    class FakeGroq:
        def __init__(self, api_key, **_kwargs):
            assert api_key == "test-key"
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

        def create(self, **kwargs):
            calls.append(kwargs)
            response = json.dumps(responses[len(calls) - 1])
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(message=SimpleNamespace(content=response))
                ]
            )

    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("GROQ_MODEL", "test-model")
    monkeypatch.setattr(groq, "Groq", FakeGroq)

    profile = analyze_resume("Resume text with actual candidate facts.")
    questions = generate_interview_questions("Engineer", "mixed", profile, 4)
    answer_review = evaluate_answer(
        "Engineer", "How did you solve it?", "I tested my solution.", profile
    )
    follow_up = generate_follow_up_question(
        "Engineer",
        "How did you solve it?",
        "I tested my solution.",
        answer_review["feedback"],
    )
    scorecard = final_interview_evaluation(
        "Engineer",
        profile,
        [
            {
                "question": "How did you solve it?",
                "answer": "I tested my solution.",
                "evaluation": answer_review,
            }
        ],
    )

    assert profile["skills"] == ["Python"]
    assert len(questions) == 4
    assert answer_review["needs_follow_up"] is True
    assert follow_up == "What result did you achieve?"
    assert scorecard["overall_score"] == 72
    assert len(calls) == 5
    assert all(call["model"] == "test-model" for call in calls)
    assert all(call["response_format"] == {"type": "json_object"} for call in calls)
