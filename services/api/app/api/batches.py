from uuid import UUID

from fastapi import APIRouter, HTTPException

from services.api.app.models.batch import Batch, BatchCreate
from services.api.app.services.batch_service import batch_service

router = APIRouter(prefix="/batches", tags=["batches"])


@router.post("", response_model=Batch, status_code=201)
def create_batch(payload: BatchCreate) -> Batch:
    return batch_service.create(payload)


@router.get("/{batch_id}", response_model=Batch)
def get_batch(batch_id: UUID) -> Batch:
    batch = batch_service.get(batch_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    return batch
