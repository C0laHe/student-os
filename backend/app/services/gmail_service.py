from urllib.parse import urlencode

from app.config import Settings, get_settings
from app.schemas import GoogleLoginResponse

GOOGLE_OAUTH_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GMAIL_READONLY_SCOPE = "https://www.googleapis.com/auth/gmail.readonly"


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
