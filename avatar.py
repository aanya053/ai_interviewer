"""Configuration and UI status for the future Beyond Presence integration."""

import os
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

import streamlit as st
import streamlit.components.v1 as components


OFFICIAL_API_BASE_URL = "https://api.bey.dev"
MANAGED_AGENT_BASE_URL = "https://bey.chat"


class _RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, request, file_pointer, code, message, headers, new_url):
        return None


@dataclass(frozen=True)
class BeyondPresenceConfig:
    """Server-side settings; credential values are never rendered or logged."""

    api_key: str
    base_url: str
    agent_id: str

    @classmethod
    def from_environment(cls) -> "BeyondPresenceConfig":
        return cls(
            api_key=os.getenv("BEYOND_PRESENCE_API_KEY", "").strip(),
            base_url=os.getenv("BEYOND_PRESENCE_BASE_URL", "").strip(),
            agent_id=os.getenv("BEYOND_PRESENCE_AGENT_ID", "").strip(),
        )

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.base_url)


def verify_api_key(config: BeyondPresenceConfig) -> tuple[str, str]:
    """Verify credentials only against the documented official auth resource."""
    if not config.api_key:
        return "missing", "BEYOND_PRESENCE_API_KEY is not set."
    if not config.base_url:
        return "missing", "BEYOND_PRESENCE_BASE_URL is not set."
    if config.base_url.rstrip("/") != OFFICIAL_API_BASE_URL:
        return (
            "invalid_base_url",
            "The base URL does not match the official Beyond Presence API host.",
        )

    request = Request(
        f"{OFFICIAL_API_BASE_URL}/v1/auth/verify",
        headers={"x-api-key": config.api_key},
        method="GET",
    )
    try:
        opener = build_opener(_RejectRedirects)
        with opener.open(request, timeout=10) as response:
            status_code = response.status
    except HTTPError as exc:
        if exc.code == 401:
            return "invalid_key", "Beyond Presence rejected the API key (HTTP 401)."
        return (
            "request_failed",
            f"Beyond Presence key verification failed (HTTP {exc.code}).",
        )
    except (URLError, TimeoutError, OSError):
        return (
            "connection_failed",
            "Could not reach the official Beyond Presence API. Check connectivity and retry.",
        )

    if status_code == 204:
        return "valid", "Beyond Presence accepted the API key (HTTP 204)."
    return (
        "unexpected_response",
        f"Beyond Presence returned an unexpected verification status (HTTP {status_code}).",
    )


def managed_agent_url(agent_id: str) -> str:
    """Build the documented Managed Agent embed URL from the configured ID."""
    clean_agent_id = agent_id.strip()
    if not clean_agent_id:
        raise ValueError("agent_id is required")
    return f"{MANAGED_AGENT_BASE_URL}/{quote(clean_agent_id, safe='')}"


def render_video_unavailable() -> None:
    """Render the configured Managed Agent or explain what is missing."""
    config = BeyondPresenceConfig.from_environment()
    st.subheader("Beyond Presence video interviewer")

    if config.is_configured:
        previous_result = st.session_state.get("beyond_presence_key_verification")
        if previous_result:
            status, message = previous_result
            if status == "valid":
                st.success(message)
            elif status == "invalid_key":
                st.error(message)
            else:
                st.warning(message)
        else:
            st.info(
                "The API key and base URL are present. The key has not yet been "
                "verified with Beyond Presence."
            )
        if st.button("Verify Beyond Presence API key"):
            with st.spinner("Checking the key with Beyond Presence..."):
                st.session_state["beyond_presence_key_verification"] = verify_api_key(
                    config
                )
            st.rerun()
    else:
        missing = []
        if not config.api_key:
            missing.append("BEYOND_PRESENCE_API_KEY")
        if not config.base_url:
            missing.append("BEYOND_PRESENCE_BASE_URL")
        st.info(
            "Video is not configured. Add the missing setting(s) to the project "
            f".env when you have provider credentials: {', '.join(missing)}."
        )

    if config.agent_id:
        agent_url = managed_agent_url(config.agent_id)
        st.success("Managed Agent is ready.")
        st.caption("Use the embedded interviewer below to begin the video interview.")
        components.iframe(agent_url, height=600, scrolling=True)
        st.link_button("Open interviewer in a new tab", agent_url)
    else:
        st.info(
            "To embed a Managed Agent, first create one in Beyond Presence Studio "
            "and add its agent ID as BEYOND_PRESENCE_AGENT_ID."
        )

    st.caption(
        "The Managed Agent is embedded from Beyond Presence. The optional API-key "
        "check sends one documented GET request only when you click Verify; "
        "credentials are never displayed."
    )
