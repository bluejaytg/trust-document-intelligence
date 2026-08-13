from services.api.app.models.document import DocumentType


class DocumentClassificationService:
    def classify(self, text: str) -> DocumentType:
        lowered = text.lower()
        if "statement" in lowered:
            return DocumentType.VENDOR_STATEMENT
        if "receipt" in lowered and "invoice" not in lowered:
            return DocumentType.RECEIPT
        if "invoice" in lowered:
            return DocumentType.INVOICE
        if "vendor quote" in lowered or "quotation" in lowered or "estimate" in lowered:
            return DocumentType.VENDOR_QUOTE
        if "work order" in lowered or "ticket #" in lowered or "ticket number" in lowered:
            return DocumentType.WORK_ORDER
        if "inspection report" in lowered or "inspection findings" in lowered:
            return DocumentType.INSPECTION_REPORT
        resident_terms = ("resident report", "tenant reported", "resident reported")
        if any(term in lowered for term in resident_terms):
            return DocumentType.RESIDENT_REQUEST
        return DocumentType.UNKNOWN
