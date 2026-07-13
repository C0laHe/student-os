from datetime import datetime

from app.schemas import ExtractedItemCreate, SourceEmailBase


def extract_academic_items_mock(email: SourceEmailBase) -> list[ExtractedItemCreate]:
    subject = email.subject.lower()

    if "assignment 3" in subject:
        return [
            ExtractedItemCreate(
                item_type="deadline",
                title="Submit CS201 Assignment 3",
                summary="Assignment 3 is available and must be submitted by the Friday deadline.",
                course="CS201",
                due_at=datetime(2026, 7, 17, 23, 59),
                action_required="Submit Assignment 3 on the course page.",
                confidence=0.96,
            )
        ]

    if "lecture room change" in subject:
        return [
            ExtractedItemCreate(
                item_type="announcement",
                title="HIST110 lecture moved to Humanities 204",
                summary=(
                    "The next HIST110 lecture will meet in Humanities 204 "
                    "instead of Humanities 101."
                ),
                course="HIST110",
                due_at=None,
                action_required="Go to Humanities 204 for the lecture.",
                confidence=0.91,
            )
        ]

    return []
