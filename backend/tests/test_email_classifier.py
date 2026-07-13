from datetime import datetime

from app.schemas import SourceEmailBase
from app.services.email_classifier import is_academic_email


def test_academic_classifier_matches_course_email() -> None:
    email = SourceEmailBase(
        gmail_message_id="1",
        sender="professor@example.edu",
        subject="Quiz reminder",
        received_at=datetime(2026, 7, 14),
        snippet="Your quiz opens tomorrow.",
        body_text="Quiz 2 opens tomorrow morning.",
    )

    assert is_academic_email(email)


def test_academic_classifier_ignores_unrelated_email() -> None:
    email = SourceEmailBase(
        gmail_message_id="2",
        sender="store@example.com",
        subject="Sale starts now",
        received_at=datetime(2026, 7, 14),
        snippet="Save on shoes.",
        body_text="A retail promotion.",
    )

    assert not is_academic_email(email)
