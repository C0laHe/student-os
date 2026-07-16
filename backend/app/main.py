from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import create_db_and_tables, get_db
from app.repositories import (
    create_item_if_missing,
    get_source_email_by_gmail_id,
    list_academic_items,
    upsert_source_email,
)
from app.schemas import (
    AcademicItemRead,
    ExtractedItemCreate,
    GoogleLoginResponse,
    HealthResponse,
    SourceEmailBase,
    SourceEmailDetail,
    SyncSummary,
)
from app.services.ai_service import extract_academic_items_mock
from app.services.email_classifier import is_academic_email
from app.services.gmail_service import (
    GoogleOAuthError,
    exchange_google_authorization_code,
    fetch_recent_gmail_messages,
    get_google_login_status,
    store_google_tokens,
)
from app.services.mock_data import MOCK_EMAILS

settings = get_settings()
DbSession = Annotated[Session, Depends(get_db)]


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    create_db_and_tables()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def fallback_academic_item(email: SourceEmailBase) -> ExtractedItemCreate:
    return ExtractedItemCreate(
        item_type="other",
        title=email.subject,
        summary=email.snippet or email.body_text[:180],
        course=None,
        due_at=None,
        action_required=None,
        confidence=0.5,
    )


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service=settings.app_name)


@app.get("/api/auth/google/login", response_model=GoogleLoginResponse)
def google_login() -> GoogleLoginResponse:
    return get_google_login_status()


@app.get("/api/auth/google/callback")
def google_callback(code: str | None = None, error: str | None = None) -> RedirectResponse:
    if error:
        return RedirectResponse(url=f"{settings.frontend_origin}/?google_auth=error")
    if not code:
        raise HTTPException(status_code=400, detail="Missing Google OAuth callback code.")

    try:
        tokens = exchange_google_authorization_code(code, settings)
        store_google_tokens(tokens, settings)
    except GoogleOAuthError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return RedirectResponse(url=f"{settings.frontend_origin}/?google_auth=connected")


@app.post("/api/dev/sync-mock", response_model=SyncSummary)
def sync_mock(db: DbSession) -> SyncSummary:
    academic_count = 0
    created_count = 0

    for email in MOCK_EMAILS:
        source_email = upsert_source_email(db, email)
        if not is_academic_email(email):
            continue

        academic_count += 1
        for extracted_item in extract_academic_items_mock(email):
            if create_item_if_missing(db, source_email, extracted_item):
                created_count += 1

    db.commit()
    return SyncSummary(
        source_emails_processed=len(MOCK_EMAILS),
        academic_emails_found=academic_count,
        items_created=created_count,
    )


@app.post("/api/sync", response_model=SyncSummary)
def sync_real(db: DbSession) -> SyncSummary:
    try:
        emails = fetch_recent_gmail_messages(settings)
    except GoogleOAuthError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    academic_count = 0
    created_count = 0

    for email in emails:
        source_email = upsert_source_email(db, email)
        is_academic = is_academic_email(email)
        if is_academic:
            academic_count += 1

        extracted_items = (extract_academic_items_mock(email) if is_academic else []) or [
            fallback_academic_item(email)
        ]
        for extracted_item in extracted_items:
            if create_item_if_missing(db, source_email, extracted_item):
                created_count += 1

    db.commit()
    return SyncSummary(
        source_emails_processed=len(emails),
        academic_emails_found=academic_count,
        items_created=created_count,
    )


@app.get("/api/items", response_model=list[AcademicItemRead])
def get_items(db: DbSession) -> list[AcademicItemRead]:
    return list_academic_items(db)


@app.get("/api/source-emails/{message_id}", response_model=SourceEmailDetail)
def get_source_email(message_id: str, db: DbSession) -> SourceEmailDetail:
    source_email = get_source_email_by_gmail_id(db, message_id)
    if not source_email:
        raise HTTPException(status_code=404, detail="Source email was not found.")
    return source_email
