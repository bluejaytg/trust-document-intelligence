from uuid import UUID

from services.api.app.models.batch import Batch, BatchCreate


class InMemoryBatchService:
    """Local scaffold. Replace with DynamoDB repository in the AWS milestone."""

    def __init__(self) -> None:
        self._batches: dict[UUID, Batch] = {}

    def create(self, payload: BatchCreate) -> Batch:
        batch = Batch(privacy_mode=payload.privacy_mode)
        self._batches[batch.batch_id] = batch
        return batch

    def get(self, batch_id: UUID) -> Batch | None:
        return self._batches.get(batch_id)


batch_service = InMemoryBatchService()
