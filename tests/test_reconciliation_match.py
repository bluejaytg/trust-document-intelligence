from uuid import uuid4

from services.api.app.models.accounts_payable import APDocumentData, APTransaction
from services.api.app.models.document import DocumentType, SourceDocument
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.reconciliation_service import ReconciliationService


def make_record(document_type: DocumentType, filename: str) -> NormalizedRecord:
    return NormalizedRecord(
        document_id=uuid4(),
        document_type=document_type,
        source=SourceDocument(filename=filename, page_count=1),
        privacy_mode=PrivacyMode.SANITIZED,
    )


def test_reconciliation_matches_reference_and_total() -> None:
    invoice = make_record(DocumentType.INVOICE, "invoice.pdf")
    invoice.vendor.name = "Example Supply"
    invoice.accounts_payable = APDocumentData(
        transactions=[
            APTransaction(
                invoice_number="INV-100",
                job_reference="MAPLE",
                total=25.50,
            )
        ]
    )
    statement = make_record(DocumentType.VENDOR_STATEMENT, "statement.pdf")
    statement.vendor.name = "Example Supply"
    statement.accounts_payable = APDocumentData(
        statement_entries=[
            APTransaction(
                invoice_number="INV-100",
                job_reference="MAPLE",
                total=25.50,
            )
        ]
    )

    summary = ReconciliationService().build_from_records(uuid4(), [invoice, statement])

    assert summary.matched == 1
    assert summary.balanced is True
    assert summary.entries[0].property_reference == "MAPLE"
