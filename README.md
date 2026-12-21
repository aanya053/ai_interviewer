# InterviewAI

InterviewAI is a Streamlit practice application for preparing for job interviews. It accepts a text-based PDF resume, can use Groq to create a resume profile and role-focused questions, records answers in SQLite, and creates a response-based practice scorecard.

## Features

- Email/password account creation and sign-in
- Account-specific interview history, with an isolated one-click demo session
- Public landing page with a dashboard entry point that preserves in-progress interview state
- Candidate name and target role validation
- PDF type, signature, and configurable file-size validation
- Resume text extraction with PyPDF
- Optional Groq-based resume analysis and interview-plan generation
- Resume extraction and profile analysis flow directly to interview-mode selection
- Text interview with answer tracking and contextual follow-up questions
- Pause, resume, and restore of saved interviews
- Groq answer feedback and final evaluation when the API is configured
- Clearly labelled local questions and heuristic feedback when Groq is unavailable
- SQLite persistence and restoration of saved interviews
- Optional user-triggered Beyond Presence API-key verification and Managed Agent iframe
- API keys read by the Python application and never displayed in the UI

## Accounts and demo

Account emails are normalized before lookup, and passwords are stored as salted PBKDF2-HMAC-SHA256 hashes rather than plaintext. Interview records are scoped to the signed-in account. Existing records without an owner are assigned to the first account created; demo records use a random owner scope for that Streamlit session and are not visible to other users.

The demo opens the existing interview flow without account creation. This local account system does not verify email ownership or provide password reset; add those controls and deployment-level rate limiting before exposing the app publicly.

## Requirements

- Python 3.10 or later
- A Groq API key for AI-generated analysis and feedback (optional; local fallbacks remain available)
- Beyond Presence API key and base URL for the optional key check; an agent ID is needed before a Managed Agent can be embedded

## Install and run on Windows

Open PowerShell in this project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit prints the local URL to open in your browser, usually `http://localhost:8501`.

## Environment configuration

The application loads variables from the project-root `.env` file. `.env.example` documents the supported settings. If `.env` already exists, **do not overwrite it**: add or adjust only the settings you need.

```dotenv
APP_ENV=development
APP_SECRET_KEY=replace_with_random_secret
DATABASE_URL=sqlite:///./interview_platform.db

GROQ_API_KEY=
GROQ_MODEL=llama-3.3-70b-versatile

BEYOND_PRESENCE_API_KEY=
BEYOND_PRESENCE_BASE_URL=https://api.bey.dev
BEYOND_PRESENCE_AGENT_ID=

MAX_RESUME_SIZE_MB=5
```

Set `GROQ_API_KEY` to a valid key from your Groq account to enable AI analysis. `GROQ_MODEL` is optional and defaults to `llama-3.3-70b-versatile`. Restart Streamlit after changing `.env`.

`BEYOND_PRESENCE_API_KEY`, `BEYOND_PRESENCE_BASE_URL`, and `BEYOND_PRESENCE_AGENT_ID` are read server-side by the modular video configuration. When an agent ID is present, the video screen embeds the documented Managed Agent URL at `https://bey.chat/{agent-id}`. The app also offers an explicit API-key check that calls the documented `GET /v1/auth/verify` endpoint with the `x-api-key` header only when you click its button. A `204` means the key was accepted; a `401` means it was rejected. The app does not perform this check automatically. `APP_SECRET_KEY` is included to preserve the requested configuration shape but is not currently used by the local account/session implementation.

## Data and privacy

- Resume PDFs are read from the upload and are not retained as files.
- Extracted resume text and interview responses are saved in SQLite so an in-progress session can be restored; account history is filtered by its owner scope.
- When Groq is configured, relevant resume text, questions, and submitted answers are sent to Groq for the requested AI operation. Do not upload sensitive information you do not want processed by that provider.
- Beyond Presence credentials are never shown in the UI. The API key is sent only in the user-triggered, documented key-verification request. The Managed Agent is loaded in the provider iframe using the agent ID.
- `DATABASE_URL` supports persistent SQLite paths only in this version. The app uses `streamlit_auth_users` for account hashes and adds an `owner_id` column to `streamlit_interview_records`; it does not alter legacy FastAPI tables or delete the existing database.
- The scorecard is practice guidance, not a validated employment assessment or hiring decision.

## Video mode

Video mode embeds the official [Managed Agent path](https://docs.bey.dev/get-started/quickstart/managed-agent) in an iframe at `https://bey.chat/{agent-id}`. It requires an agent created in Beyond Presence Studio and its agent ID, but does not require a create-session API call. Managed Agent conversations are currently separate from the app's Groq transcript and scorecard; connecting them would need a documented conversation-context/transcript design.

The official Python avatar plugin is `livekit-plugins-bey`, documented for a LiveKit Agents voice pipeline. That Speech-to-Video route additionally requires a Beyond Presence avatar ID, LiveKit server URL and API credentials, a publicly reachable LiveKit server, and an audio/voice-agent pipeline. Beyond Presence documents that the avatar receives the agent's spoken audio; the pipeline must handle user audio, speech recognition, LLM responses, and speech synthesis. The current app does not add LiveKit, another STT/TTS provider, or that pipeline. See the [official integration choice guide](https://docs.bey.dev/get-started/choose-path), [Python LiveKit plugin docs](https://docs.bey.dev/integrations/voice-agents/livekit), and [iframe guide](https://docs.bey.dev/integrations/web/iframe-embedding).

## Tests

The test suite uses pytest. Provider verification tests use mocked responses and do not send real requests. Install pytest separately if it is not already available:

```powershell
python -m pip install pytest
python -m pytest -q
```

The tests cover authentication, account/demo record isolation, validation, PDF text handling, no-key fallback behavior, and SQLite persistence. They do not make real Groq requests.
