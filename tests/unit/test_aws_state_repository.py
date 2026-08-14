from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

from services.api.app.models.cloud_job import CloudDocumentJob, CloudJobState
from services.api.app.models.document import DocumentType, SourceDocument
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.aws_state_repository import AwsStateRepository


class ConditionalCheckFailedException(Exception):
    pass


class FakeTable:
    def __init__(self):
        exceptions = SimpleNamespace(
            ConditionalCheckFailedException=ConditionalCheckFailedException
        )
        self.meta = SimpleNamespace(client=SimpleNamespace(exceptions=exceptions))
        self.items = {}

    @staticmethod
    def _key(item):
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

    def query(self, *, ExpressionAttributeValues, **kwargs):
        wanted = ExpressionAttributeValues[":pk"]
        matches = [dict(item) for item in self.items.values() if item.get("gsi1pk") == wanted]
        return {"Items": matches[:1]}

    def update_item(
        self,
        *,
        Key,
        UpdateExpression,
        ConditionExpression=None,
        ExpressionAttributeValues=None,
        **kwargs,
    ):
        values = ExpressionAttributeValues or {}
        key = self._key(Key)
        item = self.items[key]
        if ConditionExpression and "#state IN" in ConditionExpression:
            allowed = {
                values[":textract"],
                values[":sanitizing"],
                values[":extracting"],
            }
            lease_busy = item.get("leaseUntil", 0) >= values[":now"]
            if item["state"] not in allowed or lease_busy:
                raise ConditionalCheckFailedException()
        owner_mismatch = (
            ConditionExpression == "leaseOwner = :owner"
            and item.get("leaseOwner") != values[":owner"]
        )
        if owner_mismatch:
            raise ConditionalCheckFailedException()

        if UpdateExpression.startswith("SET leaseOwner"):
            item["leaseOwner"] = values[":owner"]
            item["leaseUntil"] = values[":until"]
            item["updatedAt"] = values[":updated"]
        elif UpdateExpression.startswith("SET #state"):
            item["state"] = values[":state"]
            item["updatedAt"] = values[":updated"]
        elif UpdateExpression.startswith("REMOVE"):
            item.pop("leaseOwner", None)
            item.pop("leaseUntil", None)
        return {}


def _job(document_id=None):
    return CloudDocumentJob(
        tenant_id="tenant-a",
        batch_id=uuid4(),
        document_id=document_id or uuid4(),
        bucket="bucket",
        object_key="tenants/tenant-a/document.pdf",
        filename="document.pdf",
        privacy_mode=PrivacyMode.SANITIZED,
        sha256="a" * 64,
    )


def test_state_repository_idempotency_lookup_and_processing_lease() -> None:
    table = FakeTable()
    repository = AwsStateRepository(table)
    job = _job()

    assert repository.create_job_if_absent(job) is True
    assert repository.create_job_if_absent(job) is False
    loaded = repository.get_job(tenant_id=job.tenant_id, document_id=job.document_id)
    assert loaded is not None
    assert loaded.document_id == job.document_id

    assert (
        repository.claim_fingerprint(
            tenant_id=job.tenant_id,
            batch_id=job.batch_id,
            sha256=job.sha256,
            document_id=job.document_id,
        )
        is None
    )
    assert (
        repository.claim_fingerprint(
            tenant_id=job.tenant_id,
            batch_id=job.batch_id,
            sha256=job.sha256,
            document_id=job.document_id,
        )
        is None
    )
    other_document = uuid4()
    assert (
        repository.claim_fingerprint(
            tenant_id=job.tenant_id,
            batch_id=job.batch_id,
            sha256=job.sha256,
            document_id=other_document,
        )
        == job.document_id
    )

    job.state = CloudJobState.TEXTRACT_STARTED
    job.textract_job_id = "textract-123"
    repository.update_job(job)
    by_textract = repository.get_by_textract_job("textract-123")
    assert by_textract is not None
    assert by_textract.document_id == job.document_id

    assert repository.try_acquire_processing_lease(job, owner="worker-1") is True
    assert repository.try_acquire_processing_lease(job, owner="worker-2") is False
    repository.update_processing_stage(
        job,
        state=CloudJobState.SANITIZING,
        owner="worker-1",
    )
    repository.release_processing_lease(job, owner="worker-1")
    assert repository.try_acquire_processing_lease(job, owner="worker-2") is True

    record = NormalizedRecord(
        document_id=job.document_id,
        document_type=DocumentType.INVOICE,
        source=SourceDocument(filename=job.filename, page_count=1, sha256=job.sha256),
        privacy_mode=job.privacy_mode,
    )
    repository.put_record(job, record)
    stored = table.items[(f"TENANT#{job.tenant_id}", f"RECORD#{job.document_id}")]
    assert stored["record"]["document_type"] == "invoice"
    assert stored["expiresAt"] > 0


def test_put_record_converts_nested_floats_to_dynamodb_decimals() -> None:
    table = FakeTable()
    repository = AwsStateRepository(table)
    job = _job()
    record = NormalizedRecord(
        document_id=job.document_id,
        document_type=DocumentType.INVOICE,
        source=SourceDocument(filename=job.filename, page_count=1, sha256=job.sha256),
        privacy_mode=job.privacy_mode,
        financial={"estimated_cost": 92.75, "invoice_amount": 100.25},
        confidence={"overall": 0.87},
        accounts_payable={
            "statement_balance": 100.25,
            "transactions": [
                {
                    "invoice_number": "SMOKE-1001",
                    "subtotal": 92.75,
                    "sales_tax": 7.5,
                    "total": 100.25,
                    "source_page": 1,
                }
            ],
        },
    )

    repository.put_record(job, record)

    stored = table.items[(f"TENANT#{job.tenant_id}", f"RECORD#{job.document_id}")]["record"]
    assert stored["financial"]["estimated_cost"] == Decimal("92.75")
    assert stored["financial"]["invoice_amount"] == Decimal("100.25")
    assert stored["confidence"]["overall"] == Decimal("0.87")
    assert stored["accounts_payable"]["statement_balance"] == Decimal("100.25")
    assert stored["accounts_payable"]["transactions"][0]["subtotal"] == Decimal("92.75")
    assert stored["accounts_payable"]["transactions"][0]["sales_tax"] == Decimal("7.5")
    assert stored["accounts_payable"]["transactions"][0]["total"] == Decimal("100.25")
    assert stored["accounts_payable"]["transactions"][0]["source_page"] == 1
