from uuid import UUID, uuid4

from fastapi import HTTPException, UploadFile

from services.api.app.config import settings
from services.api.app.models.batch import BatchState
from services.api.app.models.document import DocumentState, DocumentView, SourceDocument
from services.api.app.security.auth import Principal
from services.api.app.services.accounts_payable_extraction_service import (
    AccountsPayableExtractionService,
)
from services.api.app.services.audit_service import audit_service
from services.api.app.services.classification_service import DocumentClassificationService
from services.api.app.services.duplicate_service import DuplicateService
from services.api.app.services.local_extraction_service import LocalStructuredExtractor
from services.api.app.services.pdf_service import PdfValidationService
from services.api.app.services.privacy_service import PrivacyService
from services.api.app.services.repository import repository


class DocumentPipelineService:
    def __init__(self) -> None:
        self.pdf = PdfValidationService()
        self.duplicates = DuplicateService()
        self.privacy = PrivacyService()
        self.classifier = DocumentClassificationService()
        self.extractor = LocalStructuredExtractor()
        self.ap_extractor = AccountsPayableExtractionService()

    async def process_upload(
        self,
        *,
        batch_id: UUID,
        upload: UploadFile,
        principal: Principal,
    ) -> DocumentView:
        batch = repository.get_batch(batch_id, principal.tenant_id)
        if batch is None:
            raise HTTPException(status_code=404, detail="Batch not found")
        if batch.documents_received >= settings.max_batch_documents:
            raise HTTPException(status_code=422, detail="Batch document limit reached")

        filename = self.pdf.sanitize_filename(upload.filename)
        content = await upload.read()
        self.pdf.validate_size_and_magic(content)
        page_count, page_texts = self.pdf.read_pages(content)
        if batch.total_pages + page_count > settings.max_batch_pages:
            raise HTTPException(status_code=422, detail="Batch page limit reached")

        document_id = uuid4()
        fingerprint = self.duplicates.fingerprint(content)
        source = SourceDocument(filename=filename, page_count=page_count, sha256=fingerprint)
        duplicate_of = repository.find_fingerprint(batch_id, fingerprint)

        batch.documents_received += 1
        batch.total_pages += page_count
        batch.state = BatchState.PROCESSING

        if duplicate_of:
            document = DocumentView(
                document_id=document_id,
                batch_id=batch_id,
                state=DocumentState.DUPLICATE,
                source=source,
                privacy_mode=batch.privacy_mode,
                duplicate_of=duplicate_of,
            )
            repository.put_document(document)
            batch.duplicates_detected += 1
            audit_service.record(
                batch_id=batch_id,
                document_id=document_id,
                event_type="document_duplicate_detected",
                actor_subject=principal.subject,
                metadata={"filename": filename, "duplicate_of": str(duplicate_of)},
            )
            self._refresh_batch_state(batch_id, principal.tenant_id)
            return document

        repository.register_fingerprint(batch_id, fingerprint, document_id)
        sanitized_pages: list[str] = []
        redactions = 0
        for page_text in page_texts:
            result = self.privacy.sanitize(page_text, batch.privacy_mode)
            sanitized_pages.append(result.text)
            redactions += result.redactions

        combined_text = "\n".join(sanitized_pages).strip()
        document_type = self.classifier.classify(combined_text)

        if not combined_text:
            document = DocumentView(
                document_id=document_id,
                batch_id=batch_id,
                state=DocumentState.REVIEW_REQUIRED,
                source=source,
                document_type=document_type,
                privacy_mode=batch.privacy_mode,
                review_required=True,
                review_reasons=["ocr_required"],
            )
            repository.put_document(document)
            batch.records_requiring_review += 1
            audit_service.record(
                batch_id=batch_id,
                document_id=document_id,
                event_type="document_requires_ocr",
                actor_subject=principal.subject,
                metadata={"filename": filename, "page_count": page_count},
            )
            self._refresh_batch_state(batch_id, principal.tenant_id)
            return document

        record = self.extractor.extract(
            document_id=document_id,
            document_type=document_type,
            source=source,
            page_texts=sanitized_pages,
            privacy_mode=batch.privacy_mode,
        )
        record = self.ap_extractor.enrich(record, sanitized_pages)
        final_state = (
            DocumentState.REVIEW_REQUIRED
            if record.review.required
            else DocumentState.COMPLETED
        )
        document = DocumentView(
            document_id=document_id,
            batch_id=batch_id,
            state=final_state,
            source=source,
            document_type=document_type,
            privacy_mode=batch.privacy_mode,
            review_required=record.review.required,
            review_reasons=record.review.reasons,
        )
        repository.put_document(document)
        repository.put_record(record)
        batch.documents_processed += 1
        if record.review.required:
            batch.records_requiring_review += 1

        audit_service.record(
            batch_id=batch_id,
            document_id=document_id,
            event_type="document_processed",
            actor_subject=principal.subject,
            metadata={
                "filename": filename,
                "document_type": document_type.value,
                "page_count": page_count,
                "privacy_mode": batch.privacy_mode.value,
                "redactions": redactions,
                "review_required": record.review.required,
            },
        )
        self._refresh_batch_state(batch_id, principal.tenant_id)
        return document

    @staticmethod
    def _refresh_batch_state(batch_id: UUID, tenant_id: str) -> None:
        batch = repository.get_batch(batch_id, tenant_id)
        if batch is None:
            return
        if batch.records_requiring_review > 0:
            batch.state = BatchState.REVIEW_REQUIRED
        elif batch.documents_received > 0:
            batch.state = BatchState.COMPLETED


pipeline_service = DocumentPipelineService()
