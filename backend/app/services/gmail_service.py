from app.schemas import GoogleLoginResponse


def get_google_login_status() -> GoogleLoginResponse:
    return GoogleLoginResponse(
        authorization_url=None,
        configured=False,
        message="Google OAuth is not configured yet. Use mock sync for local development.",
    )
