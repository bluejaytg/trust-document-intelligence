from functools import lru_cache
from uuid import UUID

from services.api.app.config import settings
from services.api.app.models.audit import AuditEvent
from services.api.app.models.batch import Batch, BatchState
from services.api.app.models.cloud_job import CloudDocumentJob, CloudJobState
from services.api.app.models.document import (
    DocumentState,
    DocumentType,
    DocumentView,
    SourceDocument,
)
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.services.aws_state_repository import AwsStateRepository
from services.api.app.services.repository import repository as local_repository


class CloudApiRepository:
    """API-facing adapter over the worker DynamoDB state table.

    Workers remain authoritative for document processing. This adapter only turns
    their job/record items into the existing FastAPI response models and persists
    batch metadata created by the public API.
    """

    def __init__(self, state: AwsStateRepository) -> None:
        self.state = state

    def put_batch(self, batch: Batch) -> None:
        self.state.put_batch(batch)

    def get_batch(self, batch_id: UUID, tenant_id: str) -> Batch | None:
        batch = self.state.get_batch(tenant_id=tenant_id, batch_id=batch_id)
        if batch is None:
            return None

        jobs = self.state.list_jobs_for_batch(tenant_id=tenant_id, batch_id=batch_id)
        records = self.state.list_records_for_batch(tenant_id=tenant_id, batch_id=batch_id)
        record_by_document = {record.document_id: record for record in records}

        batch.documents_received = len(jobs)
        batch.documents_processed = sum(
            1
            for job in jobs
            if job.state in {CloudJobState.COMPLETED, CloudJobState.REVIEW_REQUIRED}
        )
        batch.documents_failed = sum(1 for job in jobs if job.state is CloudJobState.FAILED)
        batch.duplicates_detected = sum(1 for job in jobs if job.state is CloudJobState.DUPLICATE)
        batch.records_requiring_review = sum(
            1
            for job in jobs
            if job.state is CloudJobState.REVIEW_REQUIRED
            or (
                job.document_id in record_by_document
                and record_by_document[job.document_id].review.required
            )
        )
        batch.total_pages = sum(record.source.page_count or 0 for record in records)
        batch.state = self._batch_state(jobs, batch.records_requiring_review)
        return batch

    def list_documents(self, batch_id: UUID, tenant_id: str) -> list[DocumentView]:
        jobs = self.state.list_jobs_for_batch(tenant_id=tenant_id, batch_id=batch_id)
        records = self.state.list_records_for_batch(tenant_id=tenant_id, batch_id=batch_id)
        record_by_document = {record.document_id: record for record in records}
        return [self._document_view(job, record_by_document.get(job.document_id)) for job in jobs]

    def list_records(self, batch_id: UUID, tenant_id: str) -> list[NormalizedRecord]:
        if self.state.get_batch(tenant_id=tenant_id, batch_id=batch_id) is None:
            return []
        return self.state.list_records_for_batch(tenant_id=tenant_id, batch_id=batch_id)

    def get_record(self, document_id: UUID, tenant_id: str) -> NormalizedRecord | None:
        return self.state.get_record(tenant_id=tenant_id, document_id=document_id)

    def get_job(self, document_id: UUID, tenant_id: str) -> CloudDocumentJob | None:
        return self.state.get_job(tenant_id=tenant_id, document_id=document_id)

    def put_record(self, job: CloudDocumentJob, record: NormalizedRecord) -> None:
        self.state.put_record(job, record)

    def update_job(self, job: CloudDocumentJob) -> None:
        self.state.update_job(job)

    def put_audit_event(self, tenant_id: str, event: AuditEvent) -> None:
        self.state.put_audit_event(tenant_id=tenant_id, event=event)

    def list_audit_events(self, batch_id: UUID, tenant_id: str) -> list[AuditEvent]:
        return self.state.list_audit_events(tenant_id=tenant_id, batch_id=batch_id)

    @staticmethod
    def _batch_state(jobs: list[CloudDocumentJob], review_count: int) -> BatchState:
        if not jobs:
            return BatchState.CREATED
        if review_count:
            return BatchState.REVIEW_REQUIRED
        if all(job.state is CloudJobState.FAILED for job in jobs):
            return BatchState.FAILED
        terminal = {
            CloudJobState.DUPLICATE,
            CloudJobState.REVIEW_REQUIRED,
            CloudJobState.COMPLETED,
            CloudJobState.FAILED,
        }
        if all(job.state in terminal for job in jobs):
            return BatchState.COMPLETED
        return BatchState.PROCESSING

    @staticmethod
    def _document_view(
        job: CloudDocumentJob,
        record: NormalizedRecord | None,
    ) -> DocumentView:
        state_map = {
            CloudJobState.UPLOADED: DocumentState.UPLOADED,
            CloudJobState.DUPLICATE: DocumentState.DUPLICATE,
            CloudJobState.TEXTRACT_STARTED: DocumentState.OCR_PROCESSING,
            CloudJobState.SANITIZING: DocumentState.SANITIZING,
            CloudJobState.EXTRACTING: DocumentState.EXTRACTING,
            CloudJobState.REVIEW_REQUIRED: DocumentState.REVIEW_REQUIRED,
            CloudJobState.COMPLETED: DocumentState.COMPLETED,
            CloudJobState.FAILED: DocumentState.FAILED,
        }
        review_required = job.state is CloudJobState.REVIEW_REQUIRED
        review_reasons: list[str] = []
        document_type = DocumentType.UNKNOWN
        page_count = None
        if record is not None:
            review_required = review_required or record.review.required
            review_reasons = list(record.review.reasons)
            document_type = record.document_type
            page_count = record.source.page_count

        return DocumentView(
            document_id=job.document_id,
            batch_id=job.batch_id,
            state=state_map[job.state],
            source=SourceDocument(
                filename=job.filename,
                page_count=page_count,
                sha256=job.sha256,
            ),
            document_type=document_type,
            privacy_mode=job.privacy_mode,
            duplicate_of=job.duplicate_of,
            review_required=review_required,
            review_reasons=review_reasons,
        )


@lru_cache(maxsize=1)
def get_cloud_repository() -> CloudApiRepository:
    if not settings.state_table:
        raise RuntimeError("STATE_TABLE is required when CLOUD_STATE_ENABLED=true")
    import boto3

    table = boto3.resource("dynamodb", region_name=settings.aws_region).Table(settings.state_table)
    return CloudApiRepository(AwsStateRepository(table))


class RuntimeRepository:
    """Switch API persistence without changing the local processing pipeline."""

    @property
    def cloud_enabled(self) -> bool:
        return settings.cloud_state_enabled

    def put_batch(self, batch: Batch) -> None:
        if self.cloud_enabled:
            get_cloud_repository().put_batch(batch)
        else:
            local_repository.put_batch(batch)

    def get_batch(self, batch_id: UUID, tenant_id: str) -> Batch | None:
        if self.cloud_enabled:
            return get_cloud_repository().get_batch(batch_id, tenant_id)
        return local_repository.get_batch(batch_id, tenant_id)

    def list_documents(self, batch_id: UUID, tenant_id: str) -> list[DocumentView]:
        if self.cloud_enabled:
            return get_cloud_repository().list_documents(batch_id, tenant_id)
        if local_repository.get_batch(batch_id, tenant_id) is None:
            return []
        return local_repository.list_documents(batch_id)

    def list_records(self, batch_id: UUID, tenant_id: str) -> list[NormalizedRecord]:
        if self.cloud_enabled:
            return get_cloud_repository().list_records(batch_id, tenant_id)
        return local_repository.list_records(batch_id, tenant_id)

    def get_record(self, document_id: UUID, tenant_id: str) -> NormalizedRecord | None:
        if self.cloud_enabled:
            return get_cloud_repository().get_record(document_id, tenant_id)
        return local_repository.get_record(document_id, tenant_id)

    def get_cloud_job(self, document_id: UUID, tenant_id: str) -> CloudDocumentJob | None:
        if not self.cloud_enabled:
            return None
        return get_cloud_repository().get_job(document_id, tenant_id)

    def put_cloud_record(self, job: CloudDocumentJob, record: NormalizedRecord) -> None:
        if not self.cloud_enabled:
            raise RuntimeError("Cloud state is not enabled")
        get_cloud_repository().put_record(job, record)

    def update_cloud_job(self, job: CloudDocumentJob) -> None:
        if not self.cloud_enabled:
            raise RuntimeError("Cloud state is not enabled")
        get_cloud_repository().update_job(job)

    def put_audit_event(self, tenant_id: str, event: AuditEvent) -> None:
        if self.cloud_enabled:
            get_cloud_repository().put_audit_event(tenant_id, event)
        else:
            local_repository.audit_events.setdefault(event.batch_id, []).append(event)

    def list_audit_events(self, batch_id: UUID, tenant_id: str) -> list[AuditEvent]:
        if self.cloud_enabled:
            return get_cloud_repository().list_audit_events(batch_id, tenant_id)
        return list(local_repository.audit_events.get(batch_id, []))


runtime_repository = RuntimeRepository()
