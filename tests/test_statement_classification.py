from services.api.app.models.document import DocumentType
from services.api.app.services.classification_service import DocumentClassificationService


def test_statement_classification_wins_over_invoice_rows() -> None:
    text = "STATEMENT\n06/30/26\n06/01/26 0 Invoice 2606-207298 HECKLE 10.96 10.96"
    assert DocumentClassificationService().classify(text) is DocumentType.VENDOR_STATEMENT
