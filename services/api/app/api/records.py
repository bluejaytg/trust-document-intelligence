from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from services.api.app.models.normalized_record import NormalizedRecord, RecordPatch
from services.api.app.security.auth import Principal, require_principal
from services.api.app.services.record_service import record_service

router = APIRouter(prefix="/records", tags=["records"])
PrincipalDep = Annotated[Principal, Depends(require_principal)]


@router.patch("/{document_id}", response_model=NormalizedRecord)
def patch_record(
    document_id: UUID,
    payload: RecordPatch,
    principal: PrincipalDep,
) -> NormalizedRecord:
    return record_service.patch(document_id, payload, principal)
