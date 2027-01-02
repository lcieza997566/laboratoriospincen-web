from app.dashboard_auth import SESSION_MAX_AGE, create_session_token, verify_session_token
from app.settings import Settings


def test_dashboard_session_is_signed_and_expires():
    settings = Settings(
        _env_file=None,
        dashboard_username="admin@example.com",
        dashboard_password="rotated-secret-with-strong-length",
        dashboard_session_secret="a-session-secret-with-at-least-32-chars",
    )
    now = 1_800_000_000
    token = create_session_token(settings, now=now)

    assert verify_session_token(settings, token, now=now + 1)
    assert not verify_session_token(settings, token + "tampered", now=now + 1)
    assert not verify_session_token(settings, token, now=now + SESSION_MAX_AGE)


def test_dashboard_sessions_require_configured_secret():
    settings = Settings(_env_file=None, dashboard_username="admin@example.com", dashboard_password="secret")

    assert not verify_session_token(settings, "anything")
