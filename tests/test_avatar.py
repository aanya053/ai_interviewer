from urllib.error import HTTPError

import avatar
from avatar import BeyondPresenceConfig, managed_agent_url, verify_api_key


def test_managed_agent_url_uses_the_configured_id_without_exposing_extra_values():
    assert managed_agent_url(" agent-123 ") == "https://bey.chat/agent-123"


def test_beyond_presence_is_configured_only_with_both_settings(monkeypatch):
    monkeypatch.delenv("BEYOND_PRESENCE_API_KEY", raising=False)
    monkeypatch.delenv("BEYOND_PRESENCE_BASE_URL", raising=False)
    assert not BeyondPresenceConfig.from_environment().is_configured

    monkeypatch.setenv("BEYOND_PRESENCE_API_KEY", "dummy-test-key")
    monkeypatch.setenv("BEYOND_PRESENCE_BASE_URL", "https://example.invalid")
    assert BeyondPresenceConfig.from_environment().is_configured


def test_official_base_url_is_detected_as_configured(monkeypatch):
    monkeypatch.setenv("BEYOND_PRESENCE_API_KEY", "dummy-test-key")
    monkeypatch.setenv("BEYOND_PRESENCE_BASE_URL", "https://api.bey.dev")

    config = BeyondPresenceConfig.from_environment()

    assert config.base_url == "https://api.bey.dev"
    assert config.is_configured


def test_key_verification_uses_only_documented_request_and_header(monkeypatch):
    observed = {}

    class FakeResponse:
        status = 204

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    class FakeOpener:
        def open(self, request, timeout):
            observed["request"] = request
            observed["timeout"] = timeout
            return FakeResponse()

    monkeypatch.setattr(avatar, "build_opener", lambda *_args: FakeOpener())
    status, message = verify_api_key(
        BeyondPresenceConfig(
            api_key="dummy-test-key",
            base_url="https://api.bey.dev",
            agent_id="",
        )
    )

    request = observed["request"]
    assert status == "valid"
    assert message.endswith("HTTP 204).")
    assert request.full_url == "https://api.bey.dev/v1/auth/verify"
    assert request.get_method() == "GET"
    assert request.get_header("X-api-key") == "dummy-test-key"
    assert observed["timeout"] == 10


def test_key_verification_handles_401_without_exposing_credentials(monkeypatch):
    class FakeOpener:
        def open(self, _request, timeout):
            raise HTTPError(
                "https://api.bey.dev/v1/auth/verify",
                401,
                "Unauthorized",
                None,
                None,
            )

    monkeypatch.setattr(avatar, "build_opener", lambda *_args: FakeOpener())
    status, message = verify_api_key(
        BeyondPresenceConfig(
            api_key="dummy-test-key",
            base_url="https://api.bey.dev",
            agent_id="",
        )
    )
    assert status == "invalid_key"
    assert "dummy-test-key" not in message


def test_key_verification_rejects_non_official_base_before_sending_key(monkeypatch):
    def should_not_open(*_args, **_kwargs):
        raise AssertionError("A key must not be sent to a non-official host.")

    monkeypatch.setattr(avatar, "build_opener", should_not_open)
    status, _message = verify_api_key(
        BeyondPresenceConfig(
            api_key="dummy-test-key",
            base_url="https://attacker.example",
            agent_id="",
        )
    )
    assert status == "invalid_base_url"


def test_video_status_never_renders_provider_credentials(monkeypatch):
    monkeypatch.setenv("BEYOND_PRESENCE_API_KEY", "do-not-render-this")
    monkeypatch.setenv("BEYOND_PRESENCE_BASE_URL", "https://private.example.invalid")
    rendered = []

    class FakeStreamlit:
        session_state = {}

        def __getattr__(self, _name):
            return lambda message: rendered.append(str(message))

    monkeypatch.setattr(avatar, "st", FakeStreamlit())
    avatar.render_video_unavailable()

    output = " ".join(rendered)
    assert "do-not-render-this" not in output
    assert "private.example.invalid" not in output
    assert "credentials are never displayed" in output


def test_video_status_does_not_report_official_base_url_as_missing(monkeypatch):
    monkeypatch.setenv("BEYOND_PRESENCE_API_KEY", "dummy-test-key")
    monkeypatch.setenv("BEYOND_PRESENCE_BASE_URL", "https://api.bey.dev")
    rendered = []

    class FakeStreamlit:
        session_state = {}

        def __getattr__(self, _name):
            return lambda message: rendered.append(str(message))

    monkeypatch.setattr(avatar, "st", FakeStreamlit())
    avatar.render_video_unavailable()

    output = " ".join(rendered)
    assert "The API key and base URL are present" in output
    assert "BEYOND_PRESENCE_BASE_URL" not in output
