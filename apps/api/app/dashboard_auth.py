from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import time

from .settings import Settings

SESSION_COOKIE = "pincen_dashboard"
SESSION_MAX_AGE = 8 * 60 * 60


def configured(s: Settings) -> bool:
    return bool(s.dashboard_username and len(s.dashboard_password) >= 16 and len(s.dashboard_session_secret) >= 32)


def create_session_token(s: Settings, now: int | None = None) -> str:
    expires = (int(time.time()) if now is None else now) + SESSION_MAX_AGE
    payload = f"{s.dashboard_username}|{expires}"
    signature = hmac.new(s.dashboard_session_secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    token = base64.urlsafe_b64encode(f"{payload}|{signature}".encode()).decode().rstrip("=")
    return token


def verify_session_token(s: Settings, token: str, now: int | None = None) -> bool:
    if not configured(s):
        return False
    try:
        padded = token + "=" * (-len(token) % 4)
        username, expires_text, signature = base64.urlsafe_b64decode(padded).decode().rsplit("|", 2)
        expires = int(expires_text)
    except (ValueError, UnicodeDecodeError, binascii.Error):
        return False

    payload = f"{username}|{expires}"
    expected = hmac.new(s.dashboard_session_secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return (
        username == s.dashboard_username
        and expires > (int(time.time()) if now is None else now)
        and hmac.compare_digest(signature, expected)
    )
