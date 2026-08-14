from collections import Counter
from uuid import UUID

from pydantic import BaseModel

from services.api.app.services.runtime_repository import runtime_repository


class BatchSummary(BaseModel):
    documents_received: int
    documents_processed: int
    duplicates_detected: int
    records_requiring_review: int
    total_estimated_cost: float
    total_invoice_amount: float
    risk_candidates: int
    document_types: dict[str, int]


class SummaryService:
    def build(self, batch_id: UUID, tenant_id: str) -> BatchSummary | None:
        batch = runtime_repository.get_batch(batch_id, tenant_id)
        if batch is None:
            return None
        records = runtime_repository.list_records(batch_id, tenant_id)
        return BatchSummary(
            documents_received=batch.documents_received,
            documents_processed=batch.documents_processed,
            duplicates_detected=batch.duplicates_detected,
            records_requiring_review=batch.records_requiring_review,
            total_estimated_cost=round(sum(r.financial.estimated_cost or 0 for r in records), 2),
            total_invoice_amount=round(sum(r.financial.invoice_amount or 0 for r in records), 2),
            risk_candidates=sum(1 for r in records if r.risk.hard_stop_candidate),
            document_types=dict(Counter(r.document_type.value for r in records)),
        )


summary_service = SummaryService()
