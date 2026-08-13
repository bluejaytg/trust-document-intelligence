from uuid import uuid4

from services.api.app.models.document import DocumentType, SourceDocument
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.accounts_payable_extraction_service import (
    AccountsPayableExtractionService,
)


def make_record(document_type: DocumentType) -> NormalizedRecord:
    return NormalizedRecord(
        document_id=uuid4(),
        document_type=document_type,
        source=SourceDocument(filename="synthetic.pdf", page_count=2),
        privacy_mode=PrivacyMode.SANITIZED,
    )


def test_invoice_bundle_extracts_one_transaction_per_page() -> None:
    record = make_record(DocumentType.INVOICE)
    pages = [
        """Example Builders Supply
INVOICE
2606-207298
SOLD ON 6/1/2026
CUSTOMER PO#: HECKLE
Invoice Total of 10.96 due 07/10/2026.
""",
        """Example Builders Supply
INVOICE
2606-207374
SOLD ON 6/2/2026
CUSTOMER PO#: GOODLETT
Invoice Total of 32.91 due 07/10/2026.
""",
    ]

    AccountsPayableExtractionService().enrich(record, pages)

    assert len(record.accounts_payable.transactions) == 2
    assert [item.invoice_number for item in record.accounts_payable.transactions] == [
        "2606-207298",
        "2606-207374",
    ]
    assert [item.job_reference for item in record.accounts_payable.transactions] == [
        "HECKLE",
        "GOODLETT",
    ]
    assert record.financial.invoice_amount == 43.87


def test_statement_extracts_two_common_vendor_row_formats() -> None:
    record = make_record(DocumentType.VENDOR_STATEMENT)
    text = """Example Paint Inc
STATEMENT
006135488 04/29/26 MEVIDEER 20.63 20.63 006135488 20.63 ___
005079101 05/01/26 . 48.51 69.14 005079101 48.51 ___
"""

    AccountsPayableExtractionService().enrich(record, [text])

    assert len(record.accounts_payable.statement_entries) == 2
    assert record.accounts_payable.statement_entries[0].job_reference == "MEVIDEER"
    assert record.accounts_payable.statement_entries[1].job_reference is None
