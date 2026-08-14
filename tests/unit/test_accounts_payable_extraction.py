from uuid import uuid4

from services.api.app.models.aws_extraction import BedrockExtraction
from services.api.app.models.cloud_job import CloudDocumentJob
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.accounts_payable_extraction_service import (
    AccountsPayableExtractionService,
)
from services.api.app.services.aws_normalization_service import AwsNormalizationService


def _record(property_name: str | None = "/ Job"):
    job = CloudDocumentJob(
        tenant_id="smoke-test",
        batch_id=uuid4(),
        document_id=uuid4(),
        bucket="bucket",
        object_key="key",
        filename="trust-aws-smoke-test-invoice.pdf",
        privacy_mode=PrivacyMode.SANITIZED,
        sha256="a" * 64,
    )
    extraction = BedrockExtraction(
        document_type="invoice",
        property_name=property_name,
        unit_number="Unit A",
        vendor_name="Bluejay Test Hardware",
        description="Synthetic maintenance supplies",
        invoice_amount=100.0,
        confidence=0.95,
        source_pages=[1],
    )
    return AwsNormalizationService().build(
        job=job,
        extraction=extraction,
        page_count=1,
    )


def test_property_job_header_uses_following_reference_value() -> None:
    text = """SYNTHETIC TEST INVOICE
Vendor: Bluejay Test Hardware
Invoice # SMOKE-1001
Invoice Date: 08/13/2026
Property / Job
123 Test Street - Unit A
Synthetic maintenance supplies
SubTotal: $92.50
Sales Tax: $7.50
Total: $100.00
"""
    record = AccountsPayableExtractionService().enrich(_record(), [text])

    transaction = record.accounts_payable.transactions[0]
    assert transaction.invoice_number == "SMOKE-1001"
    assert transaction.job_reference == "123 Test Street - Unit A"
    assert transaction.subtotal == 92.5
    assert transaction.sales_tax == 7.5
    assert transaction.total == 100.0
    assert record.property.name == "123 Test Street - Unit A"
    assert record.financial.invoice_amount == 100.0
    assert record.review.required is False
    assert record.review.reasons == []


def test_property_job_label_fragment_is_not_persisted_as_reference() -> None:
    text = """SYNTHETIC TEST INVOICE
Invoice # SMOKE-1001
Property / Job
Invoice Date: 08/13/2026
Total: $100.00
"""
    record = AccountsPayableExtractionService().enrich(_record(), [text])

    transaction = record.accounts_payable.transactions[0]
    assert transaction.job_reference is None
    assert record.property.name is None
    assert record.review.required is True
    assert "ap_property_mapping" in record.review.reasons
