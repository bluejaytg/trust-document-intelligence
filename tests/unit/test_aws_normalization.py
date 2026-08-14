from uuid import uuid4

from services.api.app.models.aws_extraction import BedrockExtraction
from services.api.app.models.cloud_job import CloudDocumentJob
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.aws_normalization_service import AwsNormalizationService


def _job() -> CloudDocumentJob:
    return CloudDocumentJob(
        tenant_id="tenant-a",
        batch_id=uuid4(),
        document_id=uuid4(),
        bucket="bucket",
        object_key="key",
        filename="request.pdf",
        privacy_mode=PrivacyMode.SANITIZED,
        sha256="a" * 64,
    )


def test_normalization_requires_review_for_risk_and_prompt_injection() -> None:
    extraction = BedrockExtraction(
        document_type="resident_request",
        property_name="Oak Ridge",
        unit_number="204",
        maintenance_category="gas",
        risk_category="gas_suspected_leak",
        description="Resident reports smell of gas.",
        confidence=0.94,
        source_pages=[1],
        prompt_injection_candidate=True,
    )
    record = AwsNormalizationService().build(
        job=_job(),
        extraction=extraction,
        page_count=1,
    )
    assert record.risk.hard_stop_candidate is True
    assert record.security.prompt_injection_candidate is True
    assert record.review.required is True
    assert "risk_candidate" in record.review.reasons
    assert "prompt_injection_candidate" in record.review.reasons


def test_high_confidence_invoice_has_no_model_directed_review_reason() -> None:
    extraction = BedrockExtraction(
        document_type="invoice",
        property_name="123 Test Street",
        vendor_name="Bluejay Test Hardware",
        invoice_amount=100.0,
        confidence=0.95,
        source_pages=[1],
    )
    record = AwsNormalizationService().build(
        job=_job(),
        extraction=extraction,
        page_count=1,
    )
    assert record.review.required is False
    assert record.review.reasons == []


def test_normalization_rejects_property_label_fragments() -> None:
    extraction = BedrockExtraction(
        document_type="invoice",
        property_name="/ Job",
        confidence=0.95,
        source_pages=[1],
    )
    record = AwsNormalizationService().build(
        job=_job(),
        extraction=extraction,
        page_count=1,
    )
    assert record.property.name is None
