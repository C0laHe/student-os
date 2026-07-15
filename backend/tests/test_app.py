from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "Student OS"}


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


def test_source_email_lookup(client: TestClient) -> None:
    client.post("/api/dev/sync-mock")

    response = client.get("/api/source-emails/mock-cs201-assignment-3")

    assert response.status_code == 200
    assert response.json()["subject"] == "CS201 Assignment 3 due Friday"
