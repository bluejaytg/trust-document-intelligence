from uuid import uuid4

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
