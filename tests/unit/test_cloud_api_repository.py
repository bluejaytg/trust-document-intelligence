from types import SimpleNamespace
from uuid import uuid4

from services.api.app.models.batch import Batch, BatchState
from services.api.app.models.cloud_job import CloudDocumentJob, CloudJobState
from services.api.app.models.document import DocumentState, DocumentType, SourceDocument
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.aws_state_repository import AwsStateRepository
from services.api.app.services.runtime_repository import CloudApiRepository


class ConditionalCheckFailedException(Exception):
    pass


class FakeTable:
    def __init__(self) -> None:
        exceptions = SimpleNamespace(
            ConditionalCheckFailedException=ConditionalCheckFailedException
        )
        self.meta = SimpleNamespace(client=SimpleNamespace(exceptions=exceptions))
        self.items: dict[tuple[str, str], dict] = {}

    @staticmethod
    def _key(item: dict) -> tuple[str, str]:
        return item["pk"], item["sk"]

    def put_item(self, *, Item, ConditionExpression=None, **kwargs):
        key = self._key(Item)
        if ConditionExpression and key in self.items:
            raise ConditionalCheckFailedException()
        self.items[key] = dict(Item)
        return {}

    def get_item(self, *, Key, **kwargs):
        item = self.items.get(self._key(Key))
        return {"Item": dict(item)} if item else {}

    def query(self, *, ExpressionAttributeValues, IndexName=None, **kwargs):
        wanted = ExpressionAttributeValues[":pk"]
        if IndexName == "gsi1":
            matches = [
                dict(item) for item in self.items.values() if item.get("gsi1pk") == wanted
            ]
        else:
            matches = [dict(item) for item in self.items.values() if item.get("pk") == wanted]
        return {"Items": matches}


def _job(*, batch_id, document_id, state: CloudJobState) -> CloudDocumentJob:
    return CloudDocumentJob(
        tenant_id="tenant-a",
        batch_id=batch_id,
        document_id=document_id,
        bucket="bucket",
        object_key=(
            f"tenants/tenant-a/batches/{batch_id}/documents/{document_id}/document.pdf"
        ),
        filename="document.pdf",
        privacy_mode=PrivacyMode.SANITIZED,
        state=state,
    )


def test_cloud_api_repository_projects_worker_state_into_existing_api_models() -> None:
    table = FakeTable()
    state = AwsStateRepository(table)
    cloud = CloudApiRepository(state)
    batch = Batch(tenant_id="tenant-a", privacy_mode=PrivacyMode.SANITIZED)
    state.put_batch(batch)

    completed_id = uuid4()
    review_id = uuid4()
    completed = _job(
        batch_id=batch.batch_id,
        document_id=completed_id,
        state=CloudJobState.COMPLETED,
    )
    review = _job(
        batch_id=batch.batch_id,
        document_id=review_id,
        state=CloudJobState.REVIEW_REQUIRED,
    )
    state.create_job_if_absent(completed)
    state.create_job_if_absent(review)

    invoice = NormalizedRecord(
        document_id=completed_id,
        document_type=DocumentType.INVOICE,
        source=SourceDocument(filename="invoice.pdf", page_count=1),
        privacy_mode=PrivacyMode.SANITIZED,
    )
    statement = NormalizedRecord(
        document_id=review_id,
        document_type=DocumentType.VENDOR_STATEMENT,
        source=SourceDocument(filename="statement.pdf", page_count=2),
        privacy_mode=PrivacyMode.SANITIZED,
        review={"required": True, "reasons": ["property_mapping_required"]},
    )
    state.put_record(completed, invoice)
    state.put_record(review, statement)

    projected = cloud.get_batch(batch.batch_id, "tenant-a")
    assert projected is not None
    assert projected.state is BatchState.REVIEW_REQUIRED
    assert projected.documents_received == 2
    assert projected.documents_processed == 2
    assert projected.records_requiring_review == 1
    assert projected.total_pages == 3

    documents = cloud.list_documents(batch.batch_id, "tenant-a")
    assert {document.document_id for document in documents} == {completed_id, review_id}
    by_id = {document.document_id: document for document in documents}
    assert by_id[completed_id].state is DocumentState.COMPLETED
    assert by_id[completed_id].document_type is DocumentType.INVOICE
    assert by_id[review_id].state is DocumentState.REVIEW_REQUIRED
    assert by_id[review_id].review_required is True

    records = cloud.list_records(batch.batch_id, "tenant-a")
    assert {record.document_id for record in records} == {completed_id, review_id}
    assert cloud.get_batch(batch.batch_id, "tenant-b") is None


def test_cloud_batch_is_created_before_worker_jobs_exist() -> None:
    table = FakeTable()
    state = AwsStateRepository(table)
    cloud = CloudApiRepository(state)
    batch = Batch(tenant_id="tenant-a", privacy_mode=PrivacyMode.MAXIMUM)

    cloud.put_batch(batch)

    projected = cloud.get_batch(batch.batch_id, "tenant-a")
    assert projected is not None
    assert projected.state is BatchState.CREATED
    assert projected.documents_received == 0
    assert projected.privacy_mode is PrivacyMode.MAXIMUM
