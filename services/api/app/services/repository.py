from uuid import UUID

from services.api.app.models.audit import AuditEvent
from services.api.app.models.batch import Batch
from services.api.app.models.document import DocumentView
from services.api.app.models.normalized_record import NormalizedRecord


class InMemoryRepository:
    """Local-only persistence boundary.

    Production replaces this with conditional DynamoDB operations. Every read is tenant-scoped;
    callers cannot fetch a record simply by knowing another tenant's UUID.
    """

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.batches: dict[UUID, Batch] = {}
        self.documents: dict[UUID, DocumentView] = {}
        self.records: dict[UUID, NormalizedRecord] = {}
        self.audit_events: dict[UUID, list[AuditEvent]] = {}
        self.fingerprints: dict[tuple[UUID, str], UUID] = {}

    def put_batch(self, batch: Batch) -> None:
        self.batches[batch.batch_id] = batch

    def get_batch(self, batch_id: UUID, tenant_id: str) -> Batch | None:
        batch = self.batches.get(batch_id)
        if batch is None or batch.tenant_id != tenant_id:
            return None
        return batch

    def put_document(self, document: DocumentView) -> None:
        self.documents[document.document_id] = document

    def list_documents(self, batch_id: UUID) -> list[DocumentView]:
        return [doc for doc in self.documents.values() if doc.batch_id == batch_id]

    def find_fingerprint(self, batch_id: UUID, sha256: str) -> UUID | None:
        return self.fingerprints.get((batch_id, sha256))

    def register_fingerprint(self, batch_id: UUID, sha256: str, document_id: UUID) -> None:
        self.fingerprints[(batch_id, sha256)] = document_id

    def put_record(self, record: NormalizedRecord) -> None:
        self.records[record.document_id] = record

    def get_record(self, document_id: UUID, tenant_id: str) -> NormalizedRecord | None:
        document = self.documents.get(document_id)
        if document is None:
            return None
        batch = self.get_batch(document.batch_id, tenant_id)
        if batch is None:
            return None
        return self.records.get(document_id)

    def list_records(self, batch_id: UUID, tenant_id: str) -> list[NormalizedRecord]:
        if self.get_batch(batch_id, tenant_id) is None:
            return []
        document_ids = {doc.document_id for doc in self.list_documents(batch_id)}
        return [record for key, record in self.records.items() if key in document_ids]


repository = InMemoryRepository()
