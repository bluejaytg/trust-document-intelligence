from uuid import uuid4

from services.api.app.models.document import DocumentType, SourceDocument
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.accounts_payable_extraction_service import (
    AccountsPayableExtractionService,
)
from services.api.app.services.reconciliation_service import ReconciliationService


AMOUNTS = [10.96, 32.91, 33.99, 58.30, 101.18, 69.65, 25.86, 146.48, 55.97, 103.71]
JOBS = [
    "PROPERTY A",
    "PROPERTY B",
    "PROPERTY C",
    "PROPERTY D",
    "PROPERTY D",
    "PROPERTY E",
    "PROPERTY E",
    "PROPERTY F",
    "PROPERTY G",
    "PROPERTY H",
]


def make_record(document_type: DocumentType, filename: str, page_count: int) -> NormalizedRecord:
    return NormalizedRecord(
        document_id=uuid4(),
        document_type=document_type,
        source=SourceDocument(filename=filename, page_count=page_count),
        privacy_mode=PrivacyMode.SANITIZED,
    )


def test_ten_page_invoice_bundle_reconciles_to_ten_line_statement() -> None:
    extractor = AccountsPayableExtractionService()
    invoice_record = make_record(DocumentType.INVOICE, "sanitized-invoice-bundle.pdf", 10)

    pages = [
        "\n".join(
            [
                "Example Builders Supply",
                "INVOICE",
                f"Invoice # DEMO-{index:03d}",
                f"SOLD ON 6/{index}/2026",
                f"CUSTOMER PO#: {job}",
                f"Invoice Total of {amount:.2f} due 07/10/2026.",
            ]
        )
        for index, (job, amount) in enumerate(zip(JOBS, AMOUNTS, strict=True), start=1)
    ]
    extractor.enrich(invoice_record, pages)

    statement_record = make_record(DocumentType.VENDOR_STATEMENT, "sanitized-statement.pdf", 1)
    statement_lines = ["Example Builders Supply", "STATEMENT"]
    statement_lines.extend(
        f"06/{index:02d}/26 0 Invoice DEMO-{index:03d} {job} {amount:.2f} {amount:.2f}"
        for index, (job, amount) in enumerate(zip(JOBS, AMOUNTS, strict=True), start=1)
    )
    extractor.enrich(statement_record, ["\n".join(statement_lines)])

    summary = ReconciliationService().build_from_records(
        uuid4(),
        [invoice_record, statement_record],
    )

    assert len(invoice_record.accounts_payable.transactions) == 10
    assert len(statement_record.accounts_payable.statement_entries) == 10
    assert invoice_record.financial.invoice_amount == 639.01
    assert summary.statement_total == 639.01
    assert summary.invoice_total == 639.01
    assert summary.matched == 10
    assert summary.balanced is True
