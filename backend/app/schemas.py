from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import AcademicItemType


class HealthResponse(BaseModel):
    status: str
    service: str


class SourceEmailBase(BaseModel):
    gmail_message_id: str
    sender: str
    subject: str
    received_at: datetime
    snippet: str
    body_text: str


class SourceEmailRead(BaseModel):
    id: int
    gmail_message_id: str
    sender: str
    subject: str
    received_at: datetime
    snippet: str

    model_config = ConfigDict(from_attributes=True)


class SourceEmailDetail(SourceEmailRead):
    body_text: str


class ExtractedItemCreate(BaseModel):
    item_type: AcademicItemType
    title: str = Field(min_length=1, max_length=255)
    summary: str = Field(min_length=1)
    course: str | None = Field(default=None, max_length=120)
    due_at: datetime | None = None
    action_required: str | None = None
    confidence: float = Field(ge=0, le=1)


class AcademicItemRead(BaseModel):
    id: int
    item_type: AcademicItemType
    title: str
    summary: str
    course: str | None
    due_at: datetime | None
    action_required: str | None
    confidence: float
    status: str
    source_email: SourceEmailRead

    model_config = ConfigDict(from_attributes=True)


class SyncSummary(BaseModel):
    source_emails_processed: int
    academic_emails_found: int
    items_created: int


class GoogleLoginResponse(BaseModel):
    authorization_url: str | None
    configured: bool
    message: str
