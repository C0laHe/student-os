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
    SourceEmailBase(
        gmail_message_id="mock-math-midterm",
        sender="Dr. Patel <patel@university.edu>",
        subject="MATH240 midterm exam details",
        received_at=datetime(2026, 7, 12, 11, 10),
        snippet="Midterm 2 will be held on Monday at 9:00 AM in Science Hall 120.",
        body_text=(
            "MATH240 Midterm 2 is scheduled for Monday, July 20, 2026 at 9:00 AM "
            "in Science Hall 120. Bring your student ID and a calculator."
        ),
    ),
    SourceEmailBase(
        gmail_message_id="mock-office-hours-reply",
        sender="Taylor Smith <taylor.smith@university.edu>",
        subject="Re: Office hours this week",
        received_at=datetime(2026, 7, 13, 9, 5),
        snippet="Can you confirm whether Thursday at 2 PM works for you?",
        body_text=(
            "Thanks for reaching out about office hours. Can you reply to confirm "
            "whether Thursday at 2 PM works for you?"
        ),
    ),
    SourceEmailBase(
        gmail_message_id="mock-chem-lab-checklist",
        sender="Chemistry Lab <chem-lab@university.edu>",
        subject="CHEM120 lab safety checklist required",
        received_at=datetime(2026, 7, 12, 16, 45),
        snippet="Complete the safety checklist before your next lab session.",
        body_text=(
            "CHEM120 students must complete the lab safety checklist before "
            "the next lab session on Tuesday, July 14, 2026."
        ),
    ),
    SourceEmailBase(
        gmail_message_id="mock-library-workshop",
        sender="University Library <library@university.edu>",
        subject="Research workshop available this week",
        received_at=datetime(2026, 7, 13, 10, 20),
        snippet="The library is offering an optional research skills workshop this week.",
        body_text=(
            "The University Library is offering an optional research skills workshop "
            "for students who want help finding academic sources."
        ),
    ),
]
