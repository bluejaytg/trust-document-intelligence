from io import BytesIO
from uuid import uuid4

import pytest

from services.api.app.models.aws_extraction import BedrockExtraction
from services.api.app.models.cloud_job import CloudDocumentJob, CloudJobState
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.aws_document_processor import (
    AwsDocumentProcessor,
    ProcessingLeaseBusy,
)


class FakeS3:
    def __init__(self, body=b"%PDF-1.7 demo"):
        self.body = body

    def head_object(self, **kwargs):
        return {
            "ContentLength": len(self.body),
            "ContentType": "application/pdf",
            "Metadata": {"privacy-mode": "sanitized"},
        }

    def get_object(self, **kwargs):
        return {"Body": BytesIO(self.body)}


class FakeTextract:
    def __init__(self, pages=None):
        self.starts = 0
        self.start_calls = []
        self.pages = pages or [
            "Email jane@example.com\nProperty: Oak Ridge\nUnit: 204\nTotal: $450"
        ]

    def start(self, **kwargs):
        self.starts += 1
        self.start_calls.append(dict(kwargs))
        return "textract-1"

    def get_page_texts(self, job_id):
        return self.pages


class FakeSanitizer:
    def sanitize(self, text, mode):
        class Result:
            pass

        result = Result()
        result.text = text.replace("jane@example.com", "[EMAIL]")
        return result


class FakeExtractor:
    def __init__(self, document_type="invoice"):
        self.received_text = None
        self.document_type = document_type

    def extract(self, *, text, document_type):
        self.received_text = text
        return BedrockExtraction(
            document_type=self.document_type,
            property_name="Oak Ridge" if self.document_type == "invoice" else None,
            unit_number="204" if self.document_type == "invoice" else None,
            vendor_name="ABC Plumbing",
            maintenance_category="plumbing" if self.document_type == "invoice" else None,
            description="Repair" if self.document_type == "invoice" else None,
            invoice_amount=450.0 if self.document_type == "invoice" else None,
            confidence=0.95,
            source_pages=[1],
        )


class FakeState:
    def __init__(self):
        self.jobs = {}
        self.textract_job = None
        self.record = None
        self.acquire = True
        self.existing_fingerprint = None
        self.releases = 0

    def create_job_if_absent(self, job):
        if job.document_id in self.jobs:
            return False
        self.jobs[job.document_id] = job.model_copy(deep=True)
        return True

    def get_job(self, *, tenant_id, document_id):
        job = self.jobs.get(document_id)
        return job.model_copy(deep=True) if job else None

    def claim_fingerprint(self, **kwargs):
        return self.existing_fingerprint

    def update_job(self, job):
        self.jobs[job.document_id] = job.model_copy(deep=True)
        if job.textract_job_id:
            self.textract_job = job.model_copy(deep=True)

    def get_by_textract_job(self, job_id):
        return self.textract_job.model_copy(deep=True) if self.textract_job else None

    def try_acquire_processing_lease(self, job, *, owner):
        return self.acquire

    def update_processing_stage(self, job, *, state, owner):
        job.state = state
        self.update_job(job)

    def release_processing_lease(self, job, *, owner):
        self.releases += 1

    def put_record(self, job, record):
        self.record = record


def _record(batch_id, document_id):
    return {
        "s3": {
            "bucket": {"name": "bucket"},
            "object": {
                "key": (
                    f"tenants/tenant-a/batches/{batch_id}/documents/"
                    f"{document_id}/invoice.pdf"
                )
            },
        }
    }


def _processor(state=None, extractor=None, textract=None):
    state = state or FakeState()
    extractor = extractor or FakeExtractor()
    textract = textract or FakeTextract()
    return (
        AwsDocumentProcessor(
            s3_client=FakeS3(),
            textract=textract,
            sanitizer=FakeSanitizer(),
            extractor=extractor,
            state=state,
            max_document_bytes=1024,
        ),
        state,
        extractor,
    )


def test_intake_retry_resumes_uploaded_job_instead_of_stranding_it() -> None:
    processor, state, _ = _processor()
    batch_id = uuid4()
    document_id = uuid4()
    event = _record(batch_id, document_id)
    processor.start_from_s3_event(event)
    state.jobs[document_id].state = CloudJobState.UPLOADED
    state.textract_job = None
    processor.start_from_s3_event(event)
    assert state.jobs[document_id].state is CloudJobState.TEXTRACT_STARTED


def test_textract_token_is_stable_for_retry_of_same_object() -> None:
    processor, state, _ = _processor()
    batch_id = uuid4()
    document_id = uuid4()
    event = _record(batch_id, document_id)

    processor.start_from_s3_event(event)
    first_token = processor.textract.start_calls[-1]["client_request_token"]

    state.jobs[document_id].state = CloudJobState.UPLOADED
    state.textract_job = None
    processor.start_from_s3_event(event)
    second_token = processor.textract.start_calls[-1]["client_request_token"]

    assert first_token == second_token
    assert len(first_token) == 64


def test_textract_token_changes_for_same_content_at_different_object_keys() -> None:
    processor, _, _ = _processor()
    batch_id = uuid4()

    processor.start_from_s3_event(_record(batch_id, uuid4()))
    processor.start_from_s3_event(_record(batch_id, uuid4()))

    first_token = processor.textract.start_calls[-2]["client_request_token"]
    second_token = processor.textract.start_calls[-1]["client_request_token"]
    assert first_token != second_token


def test_textract_token_changes_when_content_changes_at_same_key() -> None:
    processor, state, _ = _processor()
    batch_id = uuid4()
    document_id = uuid4()
    event = _record(batch_id, document_id)

    processor.start_from_s3_event(event)
    first_token = processor.textract.start_calls[-1]["client_request_token"]

    state.jobs[document_id].state = CloudJobState.UPLOADED
    state.textract_job = None
    processor.s3.body = b"%PDF-1.7 changed content"
    processor.start_from_s3_event(event)
    second_token = processor.textract.start_calls[-1]["client_request_token"]

    assert first_token != second_token


def test_completion_sanitizes_before_extractor_and_persists_record() -> None:
    processor, state, extractor = _processor()
    batch_id = uuid4()
    document_id = uuid4()
    processor.start_from_s3_event(_record(batch_id, document_id))
    processor.complete_textract_message(
        {"JobId": "textract-1", "Status": "SUCCEEDED"},
        lease_owner="owner",
    )
    assert "jane@example.com" not in extractor.received_text
    assert "[EMAIL]" in extractor.received_text
    assert state.record.financial.invoice_amount == 450.0
    assert state.jobs[document_id].state is CloudJobState.COMPLETED


def test_completion_enriches_vendor_statement_before_persisting() -> None:
    statement_text = (
        "Example Builders Supply\n"
        "STATEMENT\n"
        "06/01/26 0 Invoice DEMO-001 PROPERTY A 10.96 10.96"
    )
    processor, state, _ = _processor(
        extractor=FakeExtractor(document_type="vendor_statement"),
        textract=FakeTextract([statement_text]),
    )
    batch_id = uuid4()
    document_id = uuid4()
    processor.start_from_s3_event(_record(batch_id, document_id))
    processor.complete_textract_message(
        {"JobId": "textract-1", "Status": "SUCCEEDED"},
        lease_owner="owner",
    )

    assert state.record.document_type.value == "vendor_statement"
    assert len(state.record.accounts_payable.statement_entries) == 1
    entry = state.record.accounts_payable.statement_entries[0]
    assert entry.invoice_number == "DEMO-001"
    assert entry.job_reference == "PROPERTY A"
    assert entry.total == 10.96
    assert state.jobs[document_id].state is CloudJobState.COMPLETED


def test_completion_duplicate_delivery_is_noop_after_terminal_state() -> None:
    processor, state, extractor = _processor()
    job = CloudDocumentJob(
        tenant_id="tenant-a",
        batch_id=uuid4(),
        document_id=uuid4(),
        bucket="bucket",
        object_key="key",
        filename="invoice.pdf",
        privacy_mode=PrivacyMode.SANITIZED,
        state=CloudJobState.COMPLETED,
        textract_job_id="textract-1",
    )
    state.textract_job = job
    processor.complete_textract_message(
        {"JobId": "textract-1", "Status": "SUCCEEDED"},
        lease_owner="owner",
    )
    assert extractor.received_text is None


def test_busy_processing_lease_causes_retry_signal() -> None:
    processor, state, _ = _processor()
    processor.start_from_s3_event(_record(uuid4(), uuid4()))
    state.acquire = False
    with pytest.raises(ProcessingLeaseBusy):
        processor.complete_textract_message(
            {"JobId": "textract-1", "Status": "SUCCEEDED"},
            lease_owner="owner",
        )
