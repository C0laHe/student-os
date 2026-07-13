from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AcademicItemType(StrEnum):
    information = "information"
    deadline = "deadline"
    action_item = "action_item"
    other = "other"


class SourceEmail(Base):
    __tablename__ = "source_emails"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    gmail_message_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    sender: Mapped[str] = mapped_column(String(255))
    subject: Mapped[str] = mapped_column(String(500))
    received_at: Mapped[datetime] = mapped_column(DateTime)
    snippet: Mapped[str] = mapped_column(Text)
    body_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    items: Mapped[list["AcademicItem"]] = relationship(
        back_populates="source_email",
        cascade="all, delete-orphan",
    )


class AcademicItem(Base):
    __tablename__ = "academic_items"
    __table_args__ = (
        UniqueConstraint("source_email_id", "title", "item_type", name="uq_item_source_title_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    item_type: Mapped[AcademicItemType] = mapped_column(Enum(AcademicItemType))
    title: Mapped[str] = mapped_column(String(255))
    summary: Mapped[str] = mapped_column(Text)
    course: Mapped[str | None] = mapped_column(String(120), nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    action_required: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(50), default="new")
    source_email_id: Mapped[int] = mapped_column(ForeignKey("source_emails.id"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    source_email: Mapped[SourceEmail] = relationship(back_populates="items")
