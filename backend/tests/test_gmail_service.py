from urllib.parse import parse_qs, urlparse

from app.config import Settings
from app.services import gmail_service
from app.services.gmail_service import (
    GMAIL_READONLY_SCOPE,
    exchange_google_authorization_code,
    get_google_login_status,
    parse_gmail_message,
    store_google_tokens,
)


def test_google_login_status_builds_readonly_oauth_url_without_secret() -> None:
    settings = Settings(
        google_client_id="local-client-id",
        google_client_secret="local-client-secret",
        google_redirect_uri="http://localhost:8000/api/auth/google/callback",
    )

    response = get_google_login_status(settings)

    assert response.configured is True
    assert response.authorization_url is not None
    assert "local-client-secret" not in response.authorization_url

    parsed_url = urlparse(response.authorization_url)
    query = parse_qs(parsed_url.query)

    assert parsed_url.scheme == "https"
    assert parsed_url.netloc == "accounts.google.com"
    assert query["client_id"] == ["local-client-id"]
    assert query["redirect_uri"] == ["http://localhost:8000/api/auth/google/callback"]
    assert query["response_type"] == ["code"]
    assert query["scope"] == [GMAIL_READONLY_SCOPE]
    assert query["access_type"] == ["offline"]
    assert query["prompt"] == ["consent"]


def test_google_login_status_stays_unconfigured_without_secret() -> None:
    settings = Settings(
        google_client_id="local-client-id",
        google_client_secret=None,
        google_redirect_uri="http://localhost:8000/api/auth/google/callback",
    )

    response = get_google_login_status(settings)

    assert response.configured is False
    assert response.authorization_url is None


def test_exchange_google_authorization_code_posts_to_google_token_endpoint(monkeypatch) -> None:
    captured: dict[str, object] = {}

    class FakeResponse:
        def __enter__(self) -> "FakeResponse":
            return self

        def __exit__(self, *_: object) -> None:
            return None

        def read(self) -> bytes:
            return b'{"access_token": "access", "refresh_token": "refresh"}'

    def fake_urlopen(request, timeout: int, context) -> FakeResponse:
        captured["url"] = request.full_url
        captured["body"] = request.data.decode()
        captured["timeout"] = timeout
        captured["context"] = context
        return FakeResponse()

    monkeypatch.setattr(gmail_service, "urlopen", fake_urlopen)
    settings = Settings(
        google_client_id="local-client-id",
        google_client_secret="local-client-secret",
        google_redirect_uri="http://localhost:8000/api/auth/google/callback",
    )

    tokens = exchange_google_authorization_code("temporary-code", settings)

    assert tokens == {"access_token": "access", "refresh_token": "refresh"}
    assert captured["url"] == gmail_service.GOOGLE_OAUTH_TOKEN_URL
    posted = parse_qs(captured["body"])
    assert posted["code"] == ["temporary-code"]
    assert posted["client_id"] == ["local-client-id"]
    assert posted["client_secret"] == ["local-client-secret"]
    assert posted["redirect_uri"] == ["http://localhost:8000/api/auth/google/callback"]
    assert posted["grant_type"] == ["authorization_code"]
    assert captured["timeout"] == 15
    assert captured["context"] is not None


def test_store_google_tokens_writes_local_file_with_private_permissions(tmp_path) -> None:
    token_path = tmp_path / "google_tokens.json"
    settings = Settings(google_token_store_path=str(token_path))

    saved_path = store_google_tokens({"access_token": "access"}, settings)

    assert saved_path == token_path
    assert token_path.read_text(encoding="utf-8") == '{\n  "access_token": "access"\n}'
    assert token_path.stat().st_mode & 0o777 == 0o600


def test_parse_gmail_message_decodes_headers_and_body() -> None:
    message = {
        "id": "gmail-message-1",
        "internalDate": "1784133900000",
        "snippet": "Assignment 3 is available.",
        "payload": {
            "headers": [
                {"name": "From", "value": "Prof. Rivera <rivera@university.edu>"},
                {"name": "Subject", "value": "CS201 Assignment 3 due Friday"},
            ],
            "parts": [
                {
                    "mimeType": "text/plain",
                    "body": {
                        "data": ("QXNzaWdubWVudCAzIGlzIGF2YWlsYWJsZSBhbmQgbXVzdCBiZSBzdWJtaXR0ZWQu")
                    },
                }
            ],
        },
    }

    parsed = parse_gmail_message(message)

    assert parsed.gmail_message_id == "gmail-message-1"
    assert parsed.sender == "Prof. Rivera <rivera@university.edu>"
    assert parsed.subject == "CS201 Assignment 3 due Friday"
    assert parsed.received_at.isoformat() == "2026-07-15T16:45:00"
    assert parsed.snippet == "Assignment 3 is available."
    assert parsed.body_text == "Assignment 3 is available and must be submitted."
