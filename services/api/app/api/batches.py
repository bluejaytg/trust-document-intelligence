from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from services.api.app.models.accounts_payable import ReconciliationSummary
from services.api.app.models.audit import AuditEvent
from services.api.app.models.batch import Batch, BatchCreate
from services.api.app.models.document import DocumentView
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.security.auth import Principal, require_principal
from services.api.app.services.audit_service import audit_service
from services.api.app.services.batch_service import batch_service
from services.api.app.services.reconciliation_service import reconciliation_service
from services.api.app.services.runtime_repository import runtime_repository
from services.api.app.services.summary_service import BatchSummary, summary_service

router = APIRouter(prefix="/batches", tags=["batches"])
PrincipalDep = Annotated[Principal, Depends(require_principal)]


@router.post("", response_model=Batch, status_code=201)
def create_batch(payload: BatchCreate, principal: PrincipalDep) -> Batch:
    batch = batch_service.create(payload, tenant_id=principal.tenant_id)
    audit_service.record(
        batch_id=batch.batch_id,
        event_type="batch_created",
        actor_subject=principal.subject,
        metadata={"privacy_mode": batch.privacy_mode.value},
    )
    return batch


@router.get("/{batch_id}", response_model=Batch)
def get_batch(batch_id: UUID, principal: PrincipalDep) -> Batch:
    batch = batch_service.get(batch_id, tenant_id=principal.tenant_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    return batch


@router.get("/{batch_id}/documents", response_model=list[DocumentView])
def list_documents(batch_id: UUID, principal: PrincipalDep) -> list[DocumentView]:
    if runtime_repository.get_batch(batch_id, principal.tenant_id) is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    return runtime_repository.list_documents(batch_id, principal.tenant_id)


@router.get("/{batch_id}/records", response_model=list[NormalizedRecord])
def list_records(batch_id: UUID, principal: PrincipalDep) -> list[NormalizedRecord]:
    if runtime_repository.get_batch(batch_id, principal.tenant_id) is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    return runtime_repository.list_records(batch_id, principal.tenant_id)


@router.get("/{batch_id}/summary", response_model=BatchSummary)
def get_summary(batch_id: UUID, principal: PrincipalDep) -> BatchSummary:
    summary = summary_service.build(batch_id, principal.tenant_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    return summary


@router.get("/{batch_id}/reconciliation", response_model=ReconciliationSummary)
def get_reconciliation(batch_id: UUID, principal: PrincipalDep) -> ReconciliationSummary:
    if runtime_repository.cloud_enabled:
        if runtime_repository.get_batch(batch_id, principal.tenant_id) is None:
            raise HTTPException(status_code=404, detail="Batch not found")
        return reconciliation_service.build_from_records(
            batch_id,
            runtime_repository.list_records(batch_id, principal.tenant_id),
        )
    summary = reconciliation_service.build(batch_id, principal.tenant_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    return summary


@router.get("/{batch_id}/audit", response_model=list[AuditEvent])
def get_audit(batch_id: UUID, principal: PrincipalDep) -> list[AuditEvent]:
    if runtime_repository.get_batch(batch_id, principal.tenant_id) is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    # API-originated events remain process-local for this bridge. Worker state is
    # durable in DynamoDB and is surfaced through document lifecycle status.
    return audit_service.list_for_batch(batch_id)
