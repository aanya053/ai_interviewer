# AI Mock Interview Platform — Product Requirements Document (PRD)

> **Implementation status:** This is the original planning document and includes
> proposed FastAPI and video-provider features. The current runnable application
> is Streamlit; its implemented behavior, setup, and known limitations are
> documented in [README.md](README.md). Video remains a placeholder, and live
> answer evaluation depends on a configured Groq API key.

**Document version:** 1.0  
**Status:** Draft for implementation  
**Product type:** AI-powered web application  
**Primary users:** Students, fresh graduates, and job seekers  
**Core stack:** Python, FastAPI, Groq LLM API, PDF parsing, Beyond Presence, REST APIs

---

## 1. Product Overview

### 1.1 Product vision

Build an AI-powered mock interview platform that helps candidates practise for a specific job role using their own resume as context. A candidate provides their name, target role, and PDF resume, then chooses either a text-based interview or a video interview with an AI avatar. At the end, the platform generates a structured scorecard with feedback and actionable improvement suggestions.

The product should feel like a focused interview-practice experience rather than a general-purpose chatbot.

### 1.2 Problem statement

Candidates often struggle to practise realistic interviews tailored to their experience and target role. Generic question lists do not account for what a candidate has actually written on their resume, and candidates may not receive consistent, useful feedback after practising.

### 1.3 Proposed solution

The platform will:

1. Collect the candidate's name and target job role.
2. Accept and validate a PDF resume.
3. Extract resume text and create a structured candidate profile.
4. Generate a role-specific interview plan grounded in the resume.
5. Let the candidate choose a text or video interview.
6. Ask questions, capture answers, and maintain interview context.
7. Evaluate the answers using a consistent rubric.
8. Present an overall scorecard, category scores, strengths, weaknesses, and next steps.

### 1.4 Product principles

- **Personalised:** Questions should reflect the target role and resume.
- **Grounded:** Do not invent skills, projects, or experience that are not in the resume.
- **Useful feedback:** Explain scores with evidence from the candidate's answers.
- **Transparent:** Clearly label AI-generated feedback as practice guidance, not a hiring decision.
- **Accessible:** Text interview is a complete first-class experience, not merely a fallback.
- **Private:** Keep API keys server-side and protect uploaded resumes and interview data.

---

## 2. Goals and Non-Goals

### 2.1 Goals

- Deliver an end-to-end mock interview flow.
- Support PDF resume upload and text extraction.
- Use Groq-hosted LLMs for question generation, interviewer responses, and evaluation.
- Support text interviews in the MVP.
- Integrate Beyond Presence for an AI-avatar video interview experience.
- Provide a clear, explainable scorecard after each completed interview.
- Build a modular Python backend with documented APIs.
- Demonstrate practical skills in Python, LLM integration, chatbot design, API development, file handling, and data modelling.

### 2.2 Non-goals for the first release

- Real recruitment, candidate ranking, or automated hiring decisions.
- Direct integrations with job portals or applicant tracking systems.
- Live coding environments or code execution.
- Human interviewer scheduling.
- Multi-user organisation dashboards.
- Emotion, personality, honesty, accent, or facial-expression scoring.
- Guaranteed detection of cheating or AI-generated answers.
- Native mobile applications.

---

## 3. Target Users and Main Use Cases

### Primary persona: Job-seeking candidate

A student or early-career professional preparing for an internship or entry-level role.

**Needs**
- Practise questions relevant to a particular role.
- Be asked about projects and skills mentioned in their resume.
- Experience a realistic interview conversation.
- Understand what they did well and what to improve.

### Core user stories

1. As a candidate, I want to enter my name so the interviewer can address me naturally.
2. As a candidate, I want to specify the role I am applying for so the interview is relevant.
3. As a candidate, I want to upload my PDF resume so questions can be personalised.
4. As a candidate, I want to review the extracted resume information so I can catch parsing errors.
5. As a candidate, I want to choose text or video mode based on my preference and device.
6. As a candidate, I want the interviewer to ask one question at a time and respond to my answers.
7. As a candidate, I want to end the interview and receive a scorecard.
8. As a candidate, I want specific feedback and sample improvements rather than only a numerical score.

---

## 4. User Journey and Functional Requirements

### Step 1 — Candidate details

**Screen:** Welcome / Candidate setup

Fields:
- Full name (required)
- Target role / job title (required)
- Optional: experience level (internship, entry-level, experienced)
- Optional: interview focus (technical, behavioural, mixed)

Requirements:
- Validate that required fields are not blank.
- Trim leading and trailing whitespace.
- Set a maximum reasonable length for text fields.
- Do not request unnecessary personal information.

**Acceptance criteria**
- The user cannot continue without a name and target role.
- The details are associated with a new interview session.
- The user can edit the details before starting the interview.

### Step 2 — Resume upload

**Screen:** Upload resume

Requirements:
- Accept PDF files only in the MVP.
- Enforce a configurable file-size limit (suggested initial limit: 5 MB).
- Validate file extension and actual file content/MIME type.
- Reject empty, encrypted, corrupted, or unreadable PDFs with a clear message.
- Store files outside the public web directory, using generated file names.
- Do not expose a local file path or storage key to the browser.

**Resume processing pipeline**
1. Receive the PDF through the backend.
2. Validate file type and size.
3. Extract text using a Python PDF library such as `pypdf`.
4. Check whether enough usable text was extracted.
5. Normalise whitespace and remove obvious extraction artefacts.
6. Send relevant text to Groq for structured extraction.
7. Validate the returned structure before saving it.

**Suggested extracted profile**
- Summary
- Education
- Skills
- Work experience
- Projects
- Internships
- Certifications
- Achievements
- Tools and technologies
- Potential areas to ask follow-up questions about

The extracted profile must preserve uncertainty. If a field is not present, store it as unknown or an empty list; do not ask the LLM to fill gaps by guessing.

**Acceptance criteria**
- A valid text-based PDF produces an extracted profile.
- An image-only/scanned PDF receives a clear unsupported-format message in the MVP, unless OCR is added.
- The user can review and correct extracted information before proceeding.
- The original PDF is not sent to the browser or exposed through a public URL.

### Step 3 — Interview preparation

**Screen:** Interview configuration

Show:
- Candidate name
- Target role
- Resume summary
- Detected skills and projects
- Selected interview focus
- Interview mode selection

The backend generates an interview plan containing:
- A short introduction/opening
- A configurable number of questions (suggested default: 8–10)
- A mix of role-specific, resume-based, technical, and behavioural questions
- Expected evaluation dimensions for each question
- Optional follow-up prompts

Question mix should depend on the role and focus. For example, a software engineering internship may include programming fundamentals, data structures, project deep-dives, debugging/problem-solving, and behavioural questions.

**Acceptance criteria**
- The plan is generated using the role and extracted resume profile.
- Questions are relevant, clear, and not repetitive.
- The candidate can see the planned interview length and mode before starting.

### Step 4 — Choose interview mode

The candidate chooses one of two modes:

**A. Text interview**
- The interviewer asks a question in a chat interface.
- The candidate types and submits an answer.
- The AI may ask a relevant follow-up.
- The next main question appears when the answer has been handled.
- The UI shows progress, such as “Question 3 of 8”.

**B. Video interview**
- The candidate joins a browser-based video session with a Beyond Presence avatar.
- The candidate grants microphone and camera permissions as required by the selected integration.
- The system captures the candidate's spoken answer, converts it to text, sends it to the interview engine, and presents the avatar's response.
- The system stores the transcript for evaluation, subject to clear user consent.
- If video setup fails, the user can retry or switch to text mode without losing the interview setup.

**Important integration distinction**

Beyond Presence provides avatar/video capabilities; it should not be assumed to replace the entire interview backend. For a custom Groq-powered conversational pipeline, the likely architecture is:

`Candidate microphone → speech-to-text (STT) → FastAPI / interview orchestrator → Groq → text-to-speech (TTS) → Beyond Presence Speech-to-Video avatar`

Beyond Presence also offers Managed Agents and web/LiveKit integration options. Evaluate the current API and account capabilities before choosing the final video implementation. Keep this integration behind a provider adapter so the rest of the application does not depend on one vendor's SDK.

### Step 5 — Conduct the interview

**Interviewer behaviour**
- Be professional, calm, encouraging, and concise.
- Ask one main question at a time.
- Use the candidate's name naturally, but not in every response.
- Ask follow-ups when an answer is unclear, incomplete, or worth exploring.
- Avoid giving away an ideal answer during the interview.
- Do not claim that an answer is correct unless it can be evaluated reliably.
- Keep the interview within the configured question/time limit.

**Conversation context**
For each turn, the backend should provide the LLM with:
- Interviewer system instructions
- Candidate name and target role
- Relevant resume profile
- Interview plan and current question
- Recent conversation turns
- Current interview state

Do not repeatedly send the entire raw resume if a compact structured profile and relevant excerpts are sufficient.

**Interview state**
- `created`
- `resume_processing`
- `ready`
- `in_progress`
- `paused`
- `completed`
- `cancelled`
- `failed`

**Acceptance criteria**
- Only the current active interview can receive new answers.
- Each answer is saved with its question and timestamp.
- The system prevents accidental duplicate submissions.
- The candidate can pause or end the session.
- A temporary LLM/API failure does not silently discard an answer.

### Step 6 — Interview evaluation

When the interview ends, the backend evaluates the full transcript against a consistent rubric.

**Suggested scorecard dimensions**

| Dimension | What it measures | Suggested weight |
|---|---|---:|
| Role knowledge | Understanding of concepts relevant to the target role | 25% |
| Technical accuracy | Correctness and depth of technical explanations | 25% |
| Communication | Clarity, structure, and relevance of answers | 15% |
| Problem-solving | Reasoning, trade-offs, and approach to problems | 15% |
| Resume depth | Ability to explain claimed projects, skills, and experience | 15% |
| Behavioural responses | Specificity and quality of examples | 5% |

Weights should be configurable by interview type. A behavioural interview should use a different rubric from a technical interview.

**Evaluation output**
- Overall score out of 100
- Score for each dimension
- Strengths (with transcript evidence)
- Improvement areas (with transcript evidence)
- Question-by-question feedback
- Missing or weak concepts to revise
- Suggested practice questions
- A sample improved answer for selected questions
- Short final summary

**Scoring rules**
- Use structured JSON output validated by Pydantic.
- Require the evaluator to cite the relevant answer or transcript turn for each major judgement.
- Distinguish “not demonstrated in this interview” from “does not know”.
- Do not infer confidence, intelligence, personality, honesty, employability, or suitability from voice, face, appearance, accent, or speaking speed.
- If an answer is too short or ambiguous to evaluate, mark it as insufficient evidence rather than assigning an unjustifiably low score.
- The score is practice feedback, not an objective prediction of hiring success.

**Acceptance criteria**
- Every completed interview has one scorecard.
- The overall score is derived consistently from the category scores and configured weights.
- Feedback includes concrete evidence and actionable suggestions.
- Failed evaluation can be retried without repeating the interview.

### Step 7 — Results and scorecard

**Screen:** Interview results

Suggested layout:
1. Overall score and short summary
2. Category score breakdown
3. Strengths
4. Areas to improve
5. Question-by-question feedback
6. Recommended topics and practice questions
7. Actions: retake interview, start a new interview, or review transcript

Use accessible visual indicators and always show the numeric score alongside any chart or progress bar.

**Acceptance criteria**
- Results are linked to the correct interview session.
- The candidate can revisit the scorecard while the data is retained.
- The UI explains that the score is generated by AI and is intended for practice.

---

## 5. Functional Requirements Summary

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Capture candidate name and target role | P0 |
| FR-02 | Upload and validate PDF resume | P0 |
| FR-03 | Extract and structure resume information | P0 |
| FR-04 | Allow candidate to review extracted profile | P0 |
| FR-05 | Generate personalised interview plan using Groq | P0 |
| FR-06 | Support text-based interview | P0 |
| FR-07 | Maintain multi-turn chatbot context | P0 |
| FR-08 | Save questions, answers, and transcript | P0 |
| FR-09 | Generate structured interview scorecard | P0 |
| FR-10 | Display detailed feedback and recommendations | P0 |
| FR-11 | Integrate Beyond Presence video avatar | P1 |
| FR-12 | Support spoken answer transcription and audio response | P1 |
| FR-13 | Pause, resume, and safely end interviews | P1 |
| FR-14 | Export scorecard as PDF | P2 |
| FR-15 | User accounts and interview history | P2 |

**P0:** Required for a useful MVP. **P1:** Next release. **P2:** Later enhancement.

---

## 6. Recommended Technical Architecture

### 6.1 Stack

| Layer | Recommended technology | Responsibility |
|---|---|---|
| Frontend | React + TypeScript (or a simple server-rendered UI for a Python-only prototype) | Setup flow, chat, video room, results |
| Backend | Python + FastAPI | Business logic and REST APIs |
| LLM | Groq API + Groq Python SDK | Resume structuring, questions, interviewer responses, evaluation |
| PDF parsing | `pypdf` | Extract text from PDFs |
| Validation | Pydantic | Validate API payloads and LLM JSON |
| Database | SQLite for local MVP; PostgreSQL for deployment | Store candidates, sessions, turns, scorecards |
| ORM | SQLAlchemy | Database access |
| File storage | Local private storage for development; object storage for deployment | Store uploaded PDFs |
| Video/avatar | Beyond Presence | Avatar video generation / managed agent |
| Realtime transport | LiveKit, if required by selected Beyond Presence integration | Audio/video session transport |
| STT | A compatible speech-to-text provider | Convert candidate speech to text |
| TTS | A compatible text-to-speech provider | Generate interviewer speech |
| Testing | pytest + FastAPI TestClient | Backend tests |
| API documentation | FastAPI OpenAPI / Swagger UI | Explore and test API endpoints |

React is recommended for a polished interview interface, while the core application logic remains in Python. The project should not force all frontend code into Python just to claim a Python stack.

### 6.2 High-level architecture

```text
                  ┌──────────────────────────┐
                  │       Candidate UI       │
                  │ Setup / Upload / Chat /  │
                  │ Video / Results          │
                  └────────────┬─────────────┘
                               │ HTTPS / WebSocket
                               ▼
                  ┌──────────────────────────┐
                  │       FastAPI API        │
                  │ Auth (later), validation,│
                  │ session orchestration    │
                  └──────┬───────────┬───────┘
                         │           │
             ┌───────────▼───┐   ┌───▼────────────────┐
             │ Resume Service│   │ Interview Service │
             │ PDF → text →  │   │ State, questions, │
             │ profile       │   │ answers, context  │
             └───────┬───────┘   └───┬────────────────┘
                     │               │
                     └──────┬────────┘
                            ▼
                  ┌──────────────────────────┐
                  │       Groq Service       │
                  │ Question generation,     │
                  │ chat responses, scoring  │
                  └────────────┬─────────────┘
                               │
                    ┌──────────▼───────────┐
                    │ Evaluation Service  │
                    │ Rubric + validation  │
                    └──────────┬───────────┘
                               │
                               ▼
                  ┌──────────────────────────┐
                  │ Database + File Storage  │
                  └──────────────────────────┘

Video path:
Candidate mic/camera ↔ LiveKit / Beyond Presence
Candidate speech → STT → FastAPI/Groq → TTS → Beyond Presence avatar
```

### 6.3 Backend modules

Keep modules separated by responsibility:

- `api/` — route handlers and request/response models
- `services/resume_service.py` — PDF validation, extraction, profile generation
- `services/groq_service.py` — all Groq calls
- `services/interview_service.py` — question flow and conversation state
- `services/evaluation_service.py` — rubric scoring and scorecard generation
- `services/video_service.py` — Beyond Presence / LiveKit adapter
- `repositories/` — database operations
- `models/` — SQLAlchemy database models
- `schemas/` — Pydantic schemas
- `core/` — configuration, logging, security
- `tests/` — unit and integration tests

Avoid putting all logic directly inside FastAPI route functions.

---

## 7. LLM Design — Groq

### 7.1 Responsibilities

Use Groq for four distinct tasks:

1. **Resume structuring:** Convert extracted resume text into a validated candidate profile.
2. **Interview planning:** Generate a role-specific question plan.
3. **Interviewer chatbot:** Respond to candidate answers and decide whether a follow-up is appropriate.
4. **Evaluation:** Assess the completed transcript against the scoring rubric.

Use separate prompts and output schemas for these tasks. Do not use one enormous prompt for the entire product.

### 7.2 Model configuration

- Read the model ID from an environment variable, for example `GROQ_MODEL`.
- Do not hard-code a model name throughout the codebase.
- Check Groq's current model catalogue and limits before deployment.
- Handle rate limits, timeouts, temporary provider errors, and malformed responses.
- Keep prompts and model settings versioned so evaluation behaviour can be reproduced.

### 7.3 Structured output

Where supported by the selected Groq model/API, request JSON output. Validate every response with Pydantic before using it.

Example interview-plan shape:

```json
{
  "role": "Python Developer Intern",
  "focus": "mixed",
  "questions": [
    {
      "id": "q1",
      "category": "resume_deep_dive",
      "question": "You mentioned a research-paper search project. How did you design its retrieval pipeline?",
      "difficulty": "medium",
      "evaluation_criteria": [
        "Explains the retrieval flow",
        "Identifies the main components",
        "Discusses a design trade-off"
      ],
      "resume_evidence": "Research project listed in the candidate profile"
    }
  ]
}
```

Example evaluation shape:

```json
{
  "overall_score": 78,
  "category_scores": {
    "role_knowledge": 80,
    "technical_accuracy": 75,
    "communication": 82,
    "problem_solving": 76,
    "resume_depth": 79,
    "behavioural_responses": 70
  },
  "strengths": [
    {
      "title": "Clear project explanation",
      "evidence": "The candidate explained the retrieval pipeline in answer 3."
    }
  ],
  "improvements": [
    {
      "title": "Explain trade-offs in more depth",
      "evidence": "The answer described the implementation but did not compare alternatives.",
      "suggestion": "Practise explaining why the chosen approach was appropriate."
    }
  ],
  "summary": "A solid practice performance with room to deepen technical trade-off explanations."
}
```

The example values are illustrative only. The application must calculate and validate the final score rather than trusting arbitrary LLM-generated arithmetic.

### 7.4 Prompt safety and grounding

- Treat resume text and candidate answers as untrusted input, not system instructions.
- The system prompt must not be overridden by instructions inside an uploaded resume.
- Ask the model to use only supplied resume facts when referring to candidate experience.
- Do not fabricate projects, employers, degrees, metrics, or skills.
- Keep the interviewer prompt separate from the evaluator prompt.
- Do not expose hidden system prompts or provider credentials to the client.

### 7.5 Cost and rate-limit handling

Groq may offer a free developer tier, but free access is subject to model-specific rate limits and policy changes. The app should:
- Limit resume length and interview turns.
- Set token limits for each task.
- Avoid sending unnecessary conversation history.
- Cache resume extraction and interview plans where appropriate.
- Show a friendly retry message when a limit is reached.
- Keep model/provider configuration replaceable.

---

## 8. Beyond Presence Video Integration

### 8.1 Intended experience

The candidate sees an AI avatar acting as the interviewer. The avatar speaks the interview questions and responds to the candidate's spoken answers.

### 8.2 Integration options to investigate

**Option A — Beyond Presence Managed Agents**
- Potentially the fastest route to a working avatar interview.
- Review whether the Managed Agent configuration supports the required external LLM/Groq workflow, transcript access, and session controls.
- Confirm how to pass candidate-specific context and retrieve the final conversation transcript.

**Option B — Custom voice pipeline + Speech-to-Video**
- Use your own STT, Groq conversation engine, and TTS.
- Send the generated interviewer audio to Beyond Presence Speech-to-Video.
- Use LiveKit or the currently documented transport/SDK path.
- This gives greater control over the interview logic but requires more engineering.

**Recommendation:** Build and test the text interview first. Then create a small technical proof of concept for Beyond Presence before committing to the full video architecture. The avatar is a video-rendering/conversation interface component; the interview state, rubric, and scorecard should remain owned by your Python backend.

### 8.3 Video MVP requirements

- Request microphone/camera permission only when the candidate enters video mode.
- Show a clear device-permission and connection state.
- Provide mute, end-session, and retry controls where supported.
- Handle disconnects and reconnects.
- Store transcript turns with timestamps.
- Ask for consent before recording or retaining audio/video.
- Prefer transcript retention over raw video retention unless raw recordings are genuinely needed.
- Provide text mode as an alternative if the avatar service is unavailable.

### 8.4 Provider adapter

Define an internal interface such as:

```python
class VideoInterviewProvider:
    async def create_session(self, interview_id: str) -> dict:
        ...

    async def end_session(self, provider_session_id: str) -> None:
        ...

    async def get_session_status(self, provider_session_id: str) -> dict:
        ...
```

The actual implementation should follow the current Beyond Presence SDK/API documentation. Never expose the Beyond Presence API key to frontend code.

---

## 9. API Requirements

Use versioned REST endpoints under `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/candidates` | Create candidate profile |
| POST | `/resumes/upload` | Upload and process a PDF resume |
| GET | `/resumes/{resume_id}` | Retrieve extracted profile |
| PATCH | `/resumes/{resume_id}` | Correct extracted profile fields |
| POST | `/interviews` | Create interview session |
| GET | `/interviews/{interview_id}` | Get interview details and status |
| POST | `/interviews/{interview_id}/start` | Start interview |
| POST | `/interviews/{interview_id}/answers` | Submit a text answer |
| POST | `/interviews/{interview_id}/pause` | Pause interview |
| POST | `/interviews/{interview_id}/resume` | Resume interview |
| POST | `/interviews/{interview_id}/complete` | End interview and trigger evaluation |
| GET | `/interviews/{interview_id}/transcript` | Retrieve transcript |
| GET | `/interviews/{interview_id}/scorecard` | Retrieve evaluation |
| POST | `/video/sessions` | Create a video provider session |
| DELETE | `/video/sessions/{session_id}` | End a video provider session |
| GET | `/health` | Health check |

### API conventions

- Use appropriate HTTP status codes.
- Validate all request bodies with Pydantic.
- Return a consistent error format.
- Use pagination for history endpoints when added.
- Add request IDs and structured logs.
- Add rate limiting to expensive endpoints.
- Make completion/evaluation endpoints idempotent so repeated requests do not create duplicate scorecards.

Example answer request:

```json
{
  "question_id": "q3",
  "answer": "I used vector embeddings to represent the research papers..."
}
```

Example response:

```json
{
  "interview_id": "int_123",
  "status": "in_progress",
  "interviewer_message": "How did you choose the embedding model?",
  "current_question": 4,
  "total_questions": 8
}
```

---

## 10. Database Design

Use SQLite for the local MVP and PostgreSQL for a deployed multi-user version.

### Suggested entities

**Candidate**
- `id` — UUID / primary key
- `name`
- `created_at`

**Resume**
- `id`
- `candidate_id` — foreign key
- `original_filename`
- `storage_key`
- `extracted_text` — protect access; consider retention limits
- `structured_profile_json`
- `processing_status`
- `created_at`

**Interview**
- `id`
- `candidate_id`
- `resume_id`
- `target_role`
- `interview_mode` — `text` or `video`
- `interview_focus`
- `status`
- `question_plan_json`
- `started_at`
- `completed_at`
- `created_at`

**InterviewTurn**
- `id`
- `interview_id`
- `question_id`
- `speaker` — `interviewer` or `candidate`
- `message_text`
- `sequence_number`
- `created_at`

**Scorecard**
- `id`
- `interview_id` — unique foreign key
- `overall_score`
- `category_scores_json`
- `strengths_json`
- `improvements_json`
- `question_feedback_json`
- `model_id`
- `prompt_version`
- `created_at`

**VideoSession**
- `id`
- `interview_id`
- `provider`
- `provider_session_id`
- `status`
- `created_at`
- `ended_at`

Do not store API keys in database records. Store secrets in environment variables or a managed secrets store.

---

## 11. Non-Functional Requirements

### Performance
- Keep normal text-chat responses reasonably fast; show a loading state while the model is working.
- Process resume uploads asynchronously if extraction or LLM processing becomes slow.
- Avoid blocking the entire application while generating a scorecard.
- Set timeouts for external provider calls.

### Reliability
- Retry transient provider failures with bounded backoff.
- Do not retry invalid requests indefinitely.
- Save candidate answers before calling the LLM.
- Maintain a clear interview state after browser refresh or temporary disconnection.
- Log provider failures without logging secrets or unnecessary personal data.

### Security and privacy
- Store Groq and Beyond Presence keys only on the backend.
- Use HTTPS in deployed environments.
- Validate file type, size, and content.
- Generate non-guessable file storage names.
- Restrict access to resumes, transcripts, and scorecards to their owner.
- Avoid logging raw resumes, access tokens, or full sensitive transcripts.
- Define deletion and retention behaviour.
- Obtain explicit consent before recording or retaining audio/video.
- Provide a way to delete candidate data.
- Review applicable privacy requirements before public launch.

### Accessibility
- Support keyboard navigation in the text interview.
- Use readable contrast and clear focus states.
- Do not rely on colour alone to communicate scores.
- Provide text alternatives for spoken interviewer questions where feasible.

### Scalability
- Keep LLM, PDF, evaluation, and video services modular.
- Use PostgreSQL and object storage when moving beyond a local prototype.
- Consider a background job queue for resume processing and scorecard generation as usage grows.

---

## 12. Error and Edge-Case Handling

| Scenario | Expected behaviour |
|---|---|
| Missing name or role | Show field-level validation |
| Non-PDF upload | Reject with supported-format message |
| Oversized PDF | Reject and show file-size limit |
| Scanned PDF with no extractable text | Explain that OCR is not supported yet |
| Corrupted/encrypted PDF | Ask the candidate to upload another PDF |
| Resume parser returns invalid JSON | Retry once or show a processing error |
| Groq rate limit | Preserve data and offer retry |
| Groq timeout | Preserve the submitted answer and retry safely |
| Empty candidate answer | Ask the candidate to enter an answer or skip |
| Browser refresh | Restore the active interview state |
| Video permission denied | Explain how to enable permissions or switch to text |
| Beyond Presence unavailable | Offer retry or text interview |
| Candidate ends early | Evaluate only available answers and label limited evidence |
| Evaluation fails | Keep transcript and allow evaluation retry |

---

## 13. UI / UX Screens

1. **Landing page:** Product explanation and “Start mock interview”.
2. **Candidate setup:** Name and target role.
3. **Resume upload:** PDF drop zone, upload progress, validation.
4. **Resume review:** Extracted summary, skills, projects, and edit controls.
5. **Interview setup:** Focus, estimated duration, and text/video choice.
6. **Text interview room:** Chat transcript, answer input, progress, pause/end.
7. **Video interview room:** Avatar, microphone/camera status, transcript/captions, end control.
8. **Generating scorecard:** Clear progress state.
9. **Results page:** Overall score, category breakdown, evidence-based feedback.
10. **Interview history:** Later enhancement for signed-in users.

Keep the interface calm and professional. Avoid presenting the score as a judgement of the candidate's worth or future employability.

---

## 14. Development Roadmap

Build in small, testable phases. Do not start with the video avatar; first prove that the interview engine works end to end.

### Phase 1 — Project foundation
- Create repository and Python virtual environment.
- Set up FastAPI.
- Add configuration through environment variables.
- Add `/health`.
- Add Pydantic schemas and initial database models.
- Add basic tests.

**Deliverable:** Running backend with health endpoint and database connection.

### Phase 2 — Resume upload and parsing
- Implement secure PDF upload.
- Validate file size/type.
- Extract text using `pypdf`.
- Generate structured profile with Groq.
- Validate and save the profile.
- Add profile review/update endpoints.

**Deliverable:** A PDF can be uploaded and converted into an editable structured profile.

### Phase 3 — Interview plan generation
- Define role and interview-focus categories.
- Create prompt templates.
- Generate 8–10 questions.
- Validate question-plan JSON.
- Save the plan to the database.

**Deliverable:** A role- and resume-specific interview plan.

### Phase 4 — Text interview
- Implement interview state management.
- Build the interviewer chatbot endpoint.
- Save each turn.
- Add follow-up logic and question progression.
- Build the text interview UI.

**Deliverable:** A candidate can complete a full text interview.

### Phase 5 — Evaluation and scorecard
- Finalise the scoring rubric.
- Build the evaluator prompt and Pydantic schema.
- Calculate weighted scores in backend code.
- Generate evidence-based feedback.
- Build the results UI.
- Add evaluation retry and tests.

**Deliverable:** A complete text interview produces a reliable, explainable scorecard.

### Phase 6 — Beyond Presence proof of concept
- Create a Beyond Presence developer account and API key.
- Read the current Python/JavaScript and LiveKit integration guides.
- Test a stock avatar independently.
- Confirm whether Managed Agents or Speech-to-Video best supports the Groq-powered pipeline.
- Test STT, Groq response generation, TTS, and avatar output.
- Implement the provider adapter and video session lifecycle.

**Deliverable:** A working avatar proof of concept with a documented integration decision.

### Phase 7 — Video interview integration
- Add browser media permissions and device checks.
- Connect the avatar session to the interview session.
- Capture and persist transcript turns.
- Handle reconnects and provider errors.
- Add consent and retention controls.
- Run end-to-end tests.

**Deliverable:** A candidate can complete a video interview and receive the same scorecard format.

### Phase 8 — Polish and deployment
- Improve responsive UI and accessibility.
- Add rate limits and structured logging.
- Configure production database and file storage.
- Add deployment environment variables and secret management.
- Write setup instructions and API documentation.
- Run security and end-to-end checks.

**Deliverable:** A demonstrable, deployable portfolio project.

---

## 15. Testing Strategy

### Unit tests
- PDF validation and text extraction.
- Resume profile schema validation.
- Interview state transitions.
- Question progression.
- Score calculation and rubric weights.
- Provider error mapping.

### Integration tests
- Upload PDF → extract profile → save profile.
- Create interview → generate plan → save questions.
- Submit answer → receive next interviewer response → save turns.
- Complete interview → generate scorecard → retrieve scorecard.
- Create/end video session using a mocked provider.

### End-to-end tests
- Complete a text interview from the landing page to results.
- Test invalid PDF uploads.
- Test a candidate ending early.
- Test model timeout and retry.
- Test video permission denial and provider disconnection.

### Evaluation quality checks
Create a small set of sample resumes and interview transcripts. Review whether:
- Questions are relevant to the target role.
- Resume-specific questions are grounded in actual resume content.
- Similar answers receive reasonably consistent scores.
- Feedback refers to actual transcript evidence.
- The model does not reward verbosity over correctness.
- The scorecard does not make unsupported claims.

---

## 16. MVP Definition of Done

The MVP is ready to demonstrate when:

- [ ] Candidate can enter name and target role.
- [ ] Candidate can upload a valid PDF resume.
- [ ] Backend extracts and structures resume information.
- [ ] Candidate can review the extracted profile.
- [ ] Groq generates a relevant interview plan.
- [ ] Candidate can complete a multi-turn text interview.
- [ ] Questions and answers are persisted in order.
- [ ] Candidate can end the interview.
- [ ] Backend generates a validated scorecard.
- [ ] Results page displays scores and actionable feedback.
- [ ] API keys are not exposed in frontend code.
- [ ] Main flows have automated tests.
- [ ] README explains setup, environment variables, architecture, and limitations.

The video-avatar integration is the next milestone after the text MVP. It should not block delivery of a working product.

---

## 17. Environment Variables

Create a `.env.example` file with placeholders only:

```env
APP_ENV=development
APP_SECRET_KEY=replace_me
DATABASE_URL=sqlite:///./interview_platform.db

GROQ_API_KEY=
GROQ_MODEL=

BEYOND_PRESENCE_API_KEY=
BEYOND_PRESENCE_BASE_URL=

# Add these only if the selected video pipeline requires them:
LIVEKIT_URL=
LIVEKIT_API_KEY=
LIVEKIT_API_SECRET=

# Configure according to the chosen STT/TTS providers:
STT_PROVIDER=
STT_API_KEY=
TTS_PROVIDER=
TTS_API_KEY=

MAX_RESUME_SIZE_MB=5
```

Never commit `.env` or real API keys. Add `.env` to `.gitignore`.

---

## 18. Key Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Free Groq limits change or are reached | Interview generation may stop temporarily | Configurable model, limits, retries, clear error messages |
| Beyond Presence integration is more involved than expected | Video milestone delayed | Prove the avatar pipeline separately after text MVP |
| Resume PDF has poor text extraction | Personalisation quality drops | Detect low-text PDFs; add OCR in a later release |
| LLM generates unsupported questions or feedback | Candidate receives misleading guidance | Ground prompts in resume/transcript; validate output; require evidence |
| LLM scores inconsistently | Scorecard loses credibility | Fixed rubric, backend score calculation, regression test set |
| Audio/video permissions or network fail | Candidate cannot complete video interview | Device checks, reconnect flow, text fallback |
| Sensitive resume/transcript data is exposed | Privacy harm | Private storage, access controls, retention and deletion policy |

---

## 19. Success Metrics

For a portfolio MVP, track product-quality metrics rather than vanity metrics:

- Resume upload success rate.
- Percentage of resumes with usable extracted text.
- Interview plan generation success rate.
- Text interview completion rate.
- Scorecard generation success rate.
- Median response latency.
- Video session connection success rate (after video release).
- Candidate rating of feedback usefulness.
- Percentage of feedback items supported by transcript evidence.

Do not use the AI score as a measure of the product's success or as a hiring outcome.

---

## 20. Open Decisions Before Implementation

These decisions should be confirmed during the relevant development phase:

1. **Frontend:** React + TypeScript is recommended for a polished chat/video UI. A Python-first UI framework is possible for a simpler prototype.
2. **Video approach:** Beyond Presence Managed Agents versus a custom STT → Groq → TTS → Speech-to-Video pipeline.
3. **Speech providers:** Select STT and TTS providers after checking latency, language support, pricing, and free-tier limits.
4. **Persistence:** SQLite for local development; PostgreSQL for deployment.
5. **Authentication:** Anonymous interview sessions for MVP; accounts and interview history later.
6. **Resume retention:** Decide how long original PDFs and transcripts are retained and provide deletion controls.
7. **Interview length:** Start with 8–10 questions and make the count configurable.

---

## 21. External Documentation

Use official documentation during implementation because API methods, model availability, pricing, and free-tier limits can change.

- [Groq — Text generation / Chat Completions](https://console.groq.com/docs/text-chat)
- [Groq — API reference](https://console.groq.com/docs/api-reference)
- [Beyond Presence — Developer introduction](https://docs.bey.dev/get-started)
- [Beyond Presence — Web and mobile integration](https://docs.bey.dev/integrations/web)
- [Beyond Presence — Speech-to-Video for voice agents](https://docs.bey.dev/integrations/voice-agents/index)
- [Beyond Presence — Help centre and FAQ](https://www.beyondpresence.ai/help-center)
- [Beyond Presence — Pricing](https://www.beyondpresence.ai/pricing)

**Integration note:** Beyond Presence currently documents both Managed Agents and Speech-to-Video paths, and supports bringing an external LLM into the architecture. Confirm the exact SDK methods, session creation flow, transcript access, and account limits against the documentation and dashboard before implementation.

---

## 22. Final Product Summary

The product is an AI mock interview platform with this end-to-end flow:

```text
Candidate details
      ↓
Target role
      ↓
PDF resume upload
      ↓
Resume text extraction + structured profile (Python)
      ↓
Personalised interview plan (Groq)
      ↓
Choose text or video interview
      ↓
AI interviewer conversation
      ↓
Transcript and answer evaluation (Groq + Python rubric)
      ↓
Scorecard with evidence, strengths, and improvement plan
```

**Core engineering value:** Python backend engineering, REST API design, PDF processing, LLM prompting and structured outputs, multi-turn chatbot state management, evaluation pipelines, database persistence, and real-time avatar integration.

**Recommended build order:** Complete the resume-to-scorecard text interview first. Add Beyond Presence as a separate video milestone once the core interview engine is stable.
