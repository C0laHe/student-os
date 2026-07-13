from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import AcademicItem, SourceEmail
from app.schemas import ExtractedItemCreate, SourceEmailBase


def upsert_source_email(db: Session, email: SourceEmailBase) -> SourceEmail:
    existing = db.scalar(
        select(SourceEmail).where(SourceEmail.gmail_message_id == email.gmail_message_id)
    )
    if existing:
        existing.sender = email.sender
        existing.subject = email.subject
        existing.received_at = email.received_at
        existing.snippet = email.snippet
        existing.body_text = email.body_text
        return existing

    source_email = SourceEmail(**email.model_dump())
    db.add(source_email)
    db.flush()
    return source_email


def create_item_if_missing(
    db: Session,
    source_email: SourceEmail,
    item: ExtractedItemCreate,
) -> AcademicItem | None:
    existing = db.scalar(
        select(AcademicItem).where(
            AcademicItem.source_email_id == source_email.id,
            AcademicItem.title == item.title,
            AcademicItem.item_type == item.item_type,
        )
    )
    if existing:
        return None

    db_item = AcademicItem(source_email_id=source_email.id, **item.model_dump())
    db.add(db_item)
    db.flush()
    return db_item


def list_academic_items(db: Session) -> list[AcademicItem]:
    return list(
        db.scalars(
            select(AcademicItem)
            .options(joinedload(AcademicItem.source_email))
            .order_by(
                AcademicItem.due_at.is_(None),
                AcademicItem.due_at,
                AcademicItem.created_at.desc(),
            )
        )
    )


def get_source_email_by_gmail_id(db: Session, message_id: str) -> SourceEmail | None:
    return db.scalar(select(SourceEmail).where(SourceEmail.gmail_message_id == message_id))
