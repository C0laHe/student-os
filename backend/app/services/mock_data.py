from datetime import datetime

from app.schemas import SourceEmailBase

MOCK_EMAILS = [
    SourceEmailBase(
        gmail_message_id="mock-cs201-assignment-3",
        sender="Prof. Rivera <rivera@university.edu>",
        subject="CS201 Assignment 3 due Friday",
        received_at=datetime(2026, 7, 10, 9, 30),
        snippet="Assignment 3 has been posted and is due Friday at 11:59 PM.",
        body_text=(
            "CS201 students: Assignment 3 is now available on the course page. "
            "Please submit your solution by Friday, July 17, 2026 at 11:59 PM."
        ),
    ),
    SourceEmailBase(
        gmail_message_id="mock-history-lecture-room",
        sender="History Department <history@university.edu>",
        subject="HIST110 lecture room change",
        received_at=datetime(2026, 7, 11, 14, 15),
        snippet="Monday's lecture will meet in Humanities 204 instead of Humanities 101.",
        body_text=(
            "The HIST110 lecture on Monday, July 13 will meet in Humanities 204. "
            "No action is required beyond going to the updated room."
        ),
    ),
    SourceEmailBase(
        gmail_message_id="mock-campus-cafe",
        sender="Campus Cafe <cafe@university.edu>",
        subject="New summer menu",
        received_at=datetime(2026, 7, 12, 8, 0),
        snippet="Try the new lunch specials this week.",
        body_text="The campus cafe has new summer lunch specials available this week.",
    ),
]
