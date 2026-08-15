from uuid import uuid4

from services.api.app.models.accounts_payable import APDocumentData, APTransaction
from services.api.app.models.document import DocumentType, SourceDocument
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.export_service import export_service


def record() -> NormalizedRecord:
    return NormalizedRecord(
        document_id=uuid4(),
        document_type=DocumentType.INVOICE,
        source=SourceDocument(filename="invoice.pdf", page_count=1),
        privacy_mode=PrivacyMode.SANITIZED,
    )


def test_xlsx_and_csv_exports_are_generated() -> None:
    xlsx = export_service.to_xlsx([record()])
    csv = export_service.to_csv([record()])
    assert xlsx.startswith(b"PK")
    assert b"Source File" in csv
    assert b"invoice.pdf" in csv


def test_multi_invoice_pdf_exports_one_row_per_transaction() -> None:
    multi_invoice = NormalizedRecord(
        document_id=uuid4(),
        document_type=DocumentType.INVOICE,
        source=SourceDocument(filename="packet.pdf", page_count=2),
        privacy_mode=PrivacyMode.SANITIZED,
        accounts_payable=APDocumentData(
            transactions=[
                APTransaction(
                    invoice_number="INV-1001",
                    transaction_date="08/01/2026",
                    job_reference="Property A",
                    buyer="Buyer One",
                    total=25.50,
                    source_page=1,
                ),
                APTransaction(
                    invoice_number="INV-1002",
                    transaction_date="08/02/2026",
                    job_reference="Property B",
                    buyer="Buyer Two",
                    total=74.50,
                    source_page=2,
                ),
            ]
        ),
    )

    rows = export_service.rows([multi_invoice])

    assert len(rows) == 2
    assert rows[0][0:5] == ["packet.pdf", "invoice", "INV-1001", "08/01/2026", "Property A"]
    assert rows[0][7] == "Buyer One"
    assert rows[0][12] == 25.50
    assert rows[0][16] == "1"
    assert rows[1][0:5] == ["packet.pdf", "invoice", "INV-1002", "08/02/2026", "Property B"]
    assert rows[1][7] == "Buyer Two"
    assert rows[1][12] == 74.50
    assert rows[1][16] == "2"
