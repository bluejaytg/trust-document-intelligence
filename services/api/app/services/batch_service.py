from uuid import UUID

from services.api.app.models.batch import Batch, BatchCreate
from services.api.app.services.runtime_repository import runtime_repository


class BatchService:
    def create(self, payload: BatchCreate, *, tenant_id: str) -> Batch:
        batch = Batch(privacy_mode=payload.privacy_mode, tenant_id=tenant_id)
        runtime_repository.put_batch(batch)
        return batch

    def get(self, batch_id: UUID, *, tenant_id: str) -> Batch | None:
        return runtime_repository.get_batch(batch_id, tenant_id)


batch_service = BatchService()
