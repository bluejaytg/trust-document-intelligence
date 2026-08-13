from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field

from services.api.app.models.privacy import PrivacyMode


class DocumentType(StrEnum):
    INVOICE = "invoice"
    RECEIPT = "receipt"
    VENDOR_STATEMENT = "vendor_statement"
    VENDOR_QUOTE = "vendor_quote"
    WORK_ORDER = "work_order"
    RESIDENT_REQUEST = "resident_request"
    INSPECTION_REPORT = "inspection_report"
    UNKNOWN = "unknown"


class DocumentState(StrEnum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    HASHING = "hashing"
    DUPLICATE = "duplicate"
    OCR_PROCESSING = "ocr_processing"
    SANITIZING = "sanitizing"
    CLASSIFYING = "classifying"
    EXTRACTING = "extracting"
    VALIDATING = "validating"
    REVIEW_REQUIRED = "review_required"
    COMPLETED = "completed"
    FAILED = "failed"


class SourceDocument(BaseModel):
    filename: str = Field(min_length=1, max_length=160)
    page_count: int | None = Field(default=None, ge=1)
    sha256: str | None = None


class DocumentView(BaseModel):
    document_id: UUID
    batch_id: UUID
    state: DocumentState
    source: SourceDocument
    document_type: DocumentType = DocumentType.UNKNOWN
    privacy_mode: PrivacyMode
    duplicate_of: UUID | None = None
    review_required: bool = False
    review_reasons: list[str] = Field(default_factory=list)
