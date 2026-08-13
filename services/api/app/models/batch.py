from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from services.api.app.models.privacy import PrivacyMode


class BatchState(StrEnum):
    CREATED = "created"
    PROCESSING = "processing"
    REVIEW_REQUIRED = "review_required"
    COMPLETED = "completed"
    FAILED = "failed"


class BatchCreate(BaseModel):
    privacy_mode: PrivacyMode = PrivacyMode.SANITIZED


class Batch(BaseModel):
    batch_id: UUID = Field(default_factory=uuid4)
    tenant_id: str = Field(exclude=True)
    state: BatchState = BatchState.CREATED
    privacy_mode: PrivacyMode
    documents_received: int = 0
    documents_processed: int = 0
    documents_failed: int = 0
    duplicates_detected: int = 0
    records_requiring_review: int = 0
    total_pages: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
