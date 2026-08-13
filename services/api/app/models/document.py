from enum import StrEnum

from pydantic import BaseModel, Field


class DocumentType(StrEnum):
    INVOICE = "invoice"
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
    filename: str = Field(min_length=1)
    page_count: int | None = Field(default=None, ge=1)
    sha256: str | None = None
