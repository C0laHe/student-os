import re

from app.schemas import SourceEmailBase

ACADEMIC_TERMS = {
    "assignment",
    "deadline",
    "exam",
    "checklist",
    "lab",
    "lecture",
    "library",
    "office hours",
    "quiz",
    "registration",
    "seminar",
    "syllabus",
    "tuition",
    "workshop",
}


def is_academic_email(email: SourceEmailBase) -> bool:
    searchable_text = f"{email.sender} {email.subject} {email.snippet} {email.body_text}".lower()
    return any(re.search(rf"\b{re.escape(term)}\b", searchable_text) for term in ACADEMIC_TERMS)
