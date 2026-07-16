import json
import ssl
from base64 import urlsafe_b64decode
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import certifi

from app.config import Settings, get_settings
from app.schemas import GoogleLoginResponse, SourceEmailBase

GOOGLE_OAUTH_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_OAUTH_TOKEN_URL = "https://oauth2.googleapis.com/token"
GMAIL_READONLY_SCOPE = "https://www.googleapis.com/auth/gmail.readonly"
GMAIL_API_BASE_URL = "https://gmail.googleapis.com/gmail/v1/users/me"


class GoogleOAuthError(RuntimeError):
    pass


def build_google_authorization_url(settings: Settings) -> str:
    query = urlencode(
        {
            "client_id": settings.google_client_id,
            "redirect_uri": settings.google_redirect_uri,
            "response_type": "code",
            "scope": GMAIL_READONLY_SCOPE,
            "access_type": "offline",
            "prompt": "consent",
        }
    )
    return f"{GOOGLE_OAUTH_AUTHORIZE_URL}?{query}"


def get_google_login_status(settings: Settings | None = None) -> GoogleLoginResponse:
    settings = settings or get_settings()

    if settings.google_oauth_configured:
        return GoogleLoginResponse(
            authorization_url=build_google_authorization_url(settings),
            configured=True,
            message="Google OAuth is configured. Connect Gmail to start real inbox sync.",
        )

    return GoogleLoginResponse(
        authorization_url=None,
        configured=False,
        message="Google OAuth is not configured yet. Use mock sync for local development.",
    )


def exchange_google_authorization_code(
    code: str,
    settings: Settings | None = None,
) -> dict[str, Any]:
    settings = settings or get_settings()
    if not settings.google_oauth_configured:
        raise GoogleOAuthError("Google OAuth is not configured.")

    payload = urlencode(
        {
            "code": code,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": settings.google_redirect_uri,
            "grant_type": "authorization_code",
        }
    ).encode()
    request = Request(
        GOOGLE_OAUTH_TOKEN_URL,
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )

    try:
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        with urlopen(request, timeout=15, context=ssl_context) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise GoogleOAuthError("Google rejected the OAuth callback code.") from exc
    except (OSError, URLError, json.JSONDecodeError) as exc:
        raise GoogleOAuthError("Could not complete Google OAuth token exchange.") from exc


def store_google_tokens(tokens: dict[str, Any], settings: Settings | None = None) -> Path:
    settings = settings or get_settings()
    token_path = Path(settings.google_token_store_path)
    token_path.parent.mkdir(parents=True, exist_ok=True)
    token_path.write_text(json.dumps(tokens, indent=2), encoding="utf-8")
    token_path.chmod(0o600)
    return token_path


def load_google_tokens(settings: Settings | None = None) -> dict[str, Any]:
    settings = settings or get_settings()
    token_path = Path(settings.google_token_store_path)
    if not token_path.exists():
        raise GoogleOAuthError("Google is not connected yet.")

    try:
        return json.loads(token_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise GoogleOAuthError("Stored Google token data is invalid.") from exc


def parse_gmail_message(message: dict[str, Any]) -> SourceEmailBase:
    payload = message.get("payload") or {}
    headers = {
        str(header.get("name", "")).lower(): str(header.get("value", ""))
        for header in payload.get("headers", [])
    }
    body_text = _extract_plain_text(payload).strip() or str(message.get("snippet", ""))
    received_at = datetime.fromtimestamp(
        int(message.get("internalDate", "0")) / 1000,
        UTC,
    ).replace(tzinfo=None)

    return SourceEmailBase(
        gmail_message_id=str(message["id"]),
        sender=headers.get("from", "Unknown sender"),
        subject=headers.get("subject", "(no subject)"),
        received_at=received_at,
        snippet=str(message.get("snippet", "")),
        body_text=body_text,
    )


def fetch_recent_gmail_messages(
    settings: Settings | None = None,
    max_results: int = 10,
) -> list[SourceEmailBase]:
    settings = settings or get_settings()
    tokens = load_google_tokens(settings)
    access_token = tokens.get("access_token")
    if not access_token:
        raise GoogleOAuthError("Stored Google token data is missing an access token.")

    list_url = f"{GMAIL_API_BASE_URL}/messages?{urlencode({'maxResults': max_results})}"
    list_response = _google_api_get(list_url, access_token)
    message_ids = [message["id"] for message in list_response.get("messages", [])]
    emails: list[SourceEmailBase] = []

    for message_id in message_ids:
        message_url = f"{GMAIL_API_BASE_URL}/messages/{message_id}?{urlencode({'format': 'full'})}"
        emails.append(parse_gmail_message(_google_api_get(message_url, access_token)))

    return emails


def _google_api_get(url: str, access_token: str) -> dict[str, Any]:
    request = Request(url, headers={"Authorization": f"Bearer {access_token}"}, method="GET")
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    try:
        with urlopen(request, timeout=15, context=ssl_context) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise GoogleOAuthError("Google API request failed.") from exc
    except (OSError, URLError, json.JSONDecodeError) as exc:
        raise GoogleOAuthError("Could not read Gmail messages.") from exc


def _extract_plain_text(payload: dict[str, Any]) -> str:
    body = payload.get("body") or {}
    data = body.get("data")
    if data and payload.get("mimeType") == "text/plain":
        return _decode_gmail_body(data)

    for part in payload.get("parts", []):
        text = _extract_plain_text(part)
        if text:
            return text

    return ""


def _decode_gmail_body(data: str) -> str:
    padded_data = data + "=" * (-len(data) % 4)
    return urlsafe_b64decode(padded_data.encode()).decode("utf-8", errors="replace")
