from uuid import UUID

from fastapi import HTTPException

from services.api.app.models.batch import BatchState
from services.api.app.models.normalized_record import NormalizedRecord, RecordPatch
from services.api.app.security.auth import Principal
from services.api.app.services.audit_service import audit_service
from services.api.app.services.repository import repository


class RecordService:
    def patch(
        self,
        document_id: UUID,
        payload: RecordPatch,
        principal: Principal,
    ) -> NormalizedRecord:
        record = repository.get_record(document_id, principal.tenant_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Record not found")

        document = repository.documents[document_id]
        batch = repository.get_batch(document.batch_id, principal.tenant_id)
        if batch is None:
            raise HTTPException(status_code=404, detail="Record not found")

        if payload.property_name is not None:
            record.property.name = payload.property_name
        if payload.unit_number is not None:
            record.unit.unit_number = payload.unit_number
        if payload.vendor_name is not None:
            record.vendor.name = payload.vendor_name
        if payload.description is not None:
            record.description = payload.description
        if payload.estimated_cost is not None:
            record.financial.estimated_cost = payload.estimated_cost
        if payload.invoice_amount is not None:
            record.financial.invoice_amount = payload.invoice_amount
        if payload.maintenance_category is not None:
            record.maintenance_category = payload.maintenance_category

        if payload.mark_reviewed:
            if record.review.required and batch.records_requiring_review > 0:
                batch.records_requiring_review -= 1
            record.review.required = False
            record.review.reasons = []
            record.review.human_reviewed = True
            document.review_required = False
            document.review_reasons = []

            # Release the batch once its final review item has been resolved.
            if batch.records_requiring_review == 0 and batch.documents_received > 0:
                batch.state = BatchState.COMPLETED

        repository.put_record(record)
        repository.put_document(document)
        audit_service.record(
            batch_id=document.batch_id,
            document_id=document_id,
            event_type="record_human_updated",
            actor_subject=principal.subject,
            metadata={"mark_reviewed": payload.mark_reviewed},
        )
        return record


record_service = RecordService()
