from dataclasses import dataclass

from services.api.app.models.privacy import PrivacyMode


@dataclass(frozen=True)
class DocumentJob:
    batch_id: str
    document_id: str
    object_key: str
    privacy_mode: PrivacyMode


def process_document(job: DocumentJob) -> None:
    """Pipeline orchestration placeholder for SQS/Lambda or container worker."""
    raise NotImplementedError(f"Document worker is not connected yet: {job.document_id}")
