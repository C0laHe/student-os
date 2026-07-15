from datetime import datetime

from app.schemas import ExtractedItemCreate, SourceEmailBase


def extract_academic_items_mock(email: SourceEmailBase) -> list[ExtractedItemCreate]:
    subject = email.subject.lower()

    if "assignment 3" in subject:
        return [
            ExtractedItemCreate(
                item_type="assignment_exam",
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
                item_type="information",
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

    if "lab safety checklist" in subject:
        return [
            ExtractedItemCreate(
                item_type="assignment_exam",
                title="Complete CHEM120 lab safety checklist",
                summary="CHEM120 students need to complete the required lab safety checklist.",
                course="CHEM120",
                due_at=datetime(2026, 7, 14, 9, 0),
                action_required="Complete the lab safety checklist before the next lab session.",
                confidence=0.94,
            )
        ]

    if "midterm exam" in subject:
        return [
            ExtractedItemCreate(
                item_type="assignment_exam",
                title="MATH240 Midterm 2 exam",
                summary="Midterm 2 is scheduled in Science Hall 120.",
                course="MATH240",
                due_at=datetime(2026, 7, 20, 9, 0),
                action_required=None,
                confidence=0.93,
            )
        ]

    if "office hours" in subject:
        return [
            ExtractedItemCreate(
                item_type="other",
                title="Reply about office hours",
                summary="Taylor Smith asked you to confirm whether Thursday at 2 PM works.",
                course=None,
                due_at=None,
                action_required="Reply to confirm whether Thursday at 2 PM works.",
                confidence=0.87,
            )
        ]

    if "research workshop" in subject:
        return [
            ExtractedItemCreate(
                item_type="other",
                title="Optional library research workshop",
                summary=(
                    "The library is offering an optional workshop about finding academic sources."
                ),
                course=None,
                due_at=None,
                action_required=None,
                confidence=0.82,
            )
        ]

    return []
