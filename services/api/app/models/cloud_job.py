from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field

from services.api.app.models.privacy import PrivacyMode


class CloudJobState(StrEnum):
    UPLOADED = "uploaded"
    DUPLICATE = "duplicate"
    TEXTRACT_STARTED = "textract_started"
    SANITIZING = "sanitizing"
    EXTRACTING = "extracting"
    REVIEW_REQUIRED = "review_required"
    COMPLETED = "completed"
    FAILED = "failed"


class CloudDocumentJob(BaseModel):
    tenant_id: str = Field(min_length=1, max_length=80)
    batch_id: UUID
    document_id: UUID
    bucket: str
    object_key: str
    filename: str
    privacy_mode: PrivacyMode
    state: CloudJobState = CloudJobState.UPLOADED
    sha256: str | None = None
    textract_job_id: str | None = None
    duplicate_of: UUID | None = None
    failure_reason: str | None = None
