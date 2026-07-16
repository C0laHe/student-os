from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from app import main as app_main
from app.config import Settings
from app.schemas import SourceEmailBase


def test_health(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "Student OS"}


def test_google_login_reports_unconfigured(client: TestClient) -> None:
    response = client.get("/api/auth/google/login")

    assert response.status_code == 200
    assert response.json() == {
        "authorization_url": None,
        "configured": False,
        "message": "Google OAuth is not configured yet. Use mock sync for local development.",
    }


def test_google_callback_exchanges_code_and_redirects(
    client: TestClient,
    monkeypatch: MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    def fake_exchange(code: str, settings: Settings) -> dict[str, str]:
        captured["code"] = code
        captured["exchange_settings"] = settings
        return {
            "access_token": "test-access-token",
            "refresh_token": "test-refresh-token",
        }

    def fake_store(tokens: dict[str, str], settings: Settings) -> None:
        captured["tokens"] = tokens
        captured["store_settings"] = settings

    monkeypatch.setattr(app_main, "exchange_google_authorization_code", fake_exchange)
    monkeypatch.setattr(app_main, "store_google_tokens", fake_store)

    response = client.get(
        "/api/auth/google/callback?code=temporary-code",
        follow_redirects=False,
    )

    assert response.status_code == 307
    assert response.headers["location"] == "http://localhost:5173/?google_auth=connected"
    assert captured["code"] == "temporary-code"
    assert captured["tokens"] == {
        "access_token": "test-access-token",
        "refresh_token": "test-refresh-token",
    }


def test_google_callback_requires_code(client: TestClient) -> None:
    response = client.get("/api/auth/google/callback")

    assert response.status_code == 400
    assert response.json() == {"detail": "Missing Google OAuth callback code."}


def test_mock_sync_creates_academic_items(client: TestClient) -> None:
    sync_response = client.post("/api/dev/sync-mock")

    assert sync_response.status_code == 200
    assert sync_response.json() == {
        "source_emails_processed": 7,
        "academic_emails_found": 6,
        "items_created": 6,
    }

    items_response = client.get("/api/items")

    assert items_response.status_code == 200
    items = items_response.json()
    assert len(items) == 6
    assert {item["item_type"] for item in items} == {
        "assignment_exam",
        "information",
        "other",
    }


def test_mock_sync_is_idempotent(client: TestClient) -> None:
    assert client.post("/api/dev/sync-mock").json()["items_created"] == 6
    assert client.post("/api/dev/sync-mock").json()["items_created"] == 0


def test_real_sync_fetches_gmail_messages_and_creates_visible_items(
    client: TestClient,
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_fetch_recent_gmail_messages(settings: Settings) -> list[SourceEmailBase]:
        return [
            SourceEmailBase(
                gmail_message_id="gmail-cs201-assignment",
                sender="Prof. Rivera <rivera@university.edu>",
                subject="CS201 Assignment 3 due Friday",
                received_at="2026-07-15T16:45:00",
                snippet="Assignment 3 is available.",
                body_text="Assignment 3 is available and must be submitted by Friday.",
            )
        ]

    monkeypatch.setattr(app_main, "fetch_recent_gmail_messages", fake_fetch_recent_gmail_messages)

    response = client.post("/api/sync")

    assert response.status_code == 200
    assert response.json() == {
        "source_emails_processed": 1,
        "academic_emails_found": 1,
        "items_created": 1,
    }
    items = client.get("/api/items").json()
    assert len(items) == 1
    assert items[0]["title"] == "Submit CS201 Assignment 3"


def test_real_sync_creates_fallback_item_for_unextracted_academic_email(
    client: TestClient,
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_fetch_recent_gmail_messages(settings: Settings) -> list[SourceEmailBase]:
        return [
            SourceEmailBase(
                gmail_message_id="gmail-syllabus-update",
                sender="Registrar <registrar@university.edu>",
                subject="Syllabus update for fall seminar",
                received_at="2026-07-15T16:45:00",
                snippet="The updated syllabus is now available.",
                body_text="The updated syllabus for the fall seminar is now available.",
            )
        ]

    monkeypatch.setattr(app_main, "fetch_recent_gmail_messages", fake_fetch_recent_gmail_messages)

    response = client.post("/api/sync")

    assert response.status_code == 200
    assert response.json()["items_created"] == 1
    items = client.get("/api/items").json()
    assert items[0]["item_type"] == "other"
    assert items[0]["title"] == "Syllabus update for fall seminar"
    assert items[0]["summary"] == "The updated syllabus is now available."


def test_real_sync_creates_other_item_for_non_academic_gmail_message(
    client: TestClient,
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_fetch_recent_gmail_messages(settings: Settings) -> list[SourceEmailBase]:
        return [
            SourceEmailBase(
                gmail_message_id="gmail-random-message",
                sender="Newsletter <news@example.com>",
                subject="Campus coffee pop-up",
                received_at="2026-07-15T16:45:00",
                snippet="Free coffee is available today.",
                body_text="Free coffee is available today.",
            )
        ]

    monkeypatch.setattr(app_main, "fetch_recent_gmail_messages", fake_fetch_recent_gmail_messages)

    response = client.post("/api/sync")

    assert response.status_code == 200
    assert response.json() == {
        "source_emails_processed": 1,
        "academic_emails_found": 0,
        "items_created": 1,
    }
    items = client.get("/api/items").json()
    assert items[0]["item_type"] == "other"
    assert items[0]["title"] == "Campus coffee pop-up"


def test_source_email_lookup(client: TestClient) -> None:
    client.post("/api/dev/sync-mock")

    response = client.get("/api/source-emails/mock-cs201-assignment-3")

    assert response.status_code == 200
    assert response.json()["subject"] == "CS201 Assignment 3 due Friday"
