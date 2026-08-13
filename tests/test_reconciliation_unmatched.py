from uuid import uuid4

from services.api.app.models.accounts_payable import APDocumentData, APTransaction
from services.api.app.models.document import DocumentType, SourceDocument
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.reconciliation_service import ReconciliationService


def test_reconciliation_surfaces_unmatched_statement_line() -> None:
    statement = NormalizedRecord(
        document_id=uuid4(),
        document_type=DocumentType.VENDOR_STATEMENT,
        source=SourceDocument(filename="statement.pdf", page_count=1),
        privacy_mode=PrivacyMode.SANITIZED,
        accounts_payable=APDocumentData(
            statement_entries=[
                APTransaction(invoice_number="INV-200", job_reference="OAK", total=12.00)
            ]
        ),
    )

    summary = ReconciliationService().build_from_records(uuid4(), [statement])

    assert summary.missing_invoices == 1
    assert summary.balanced is False
