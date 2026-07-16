from urllib.parse import parse_qs, urlparse

from app.config import Settings
from app.services.gmail_service import GMAIL_READONLY_SCOPE, get_google_login_status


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
