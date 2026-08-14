from enum import StrEnum
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response

from services.api.app.security.auth import Principal, require_principal
from services.api.app.services.export_service import export_service
from services.api.app.services.reconciliation_service import reconciliation_service
from services.api.app.services.runtime_repository import runtime_repository

router = APIRouter(tags=["exports"])
PrincipalDep = Annotated[Principal, Depends(require_principal)]


class ExportFormat(StrEnum):
    XLSX = "xlsx"
    CSV = "csv"


@router.get("/batches/{batch_id}/export")
def export_batch(
    batch_id: UUID,
    principal: PrincipalDep,
    format: ExportFormat = ExportFormat.XLSX,
) -> Response:
    if runtime_repository.get_batch(batch_id, principal.tenant_id) is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    records = runtime_repository.list_records(batch_id, principal.tenant_id)

    if format is ExportFormat.CSV:
        return Response(
            content=export_service.to_csv(records),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{batch_id}.csv"'},
        )

    return Response(
        content=export_service.to_xlsx(records),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{batch_id}.xlsx"'},
    )


@router.get("/batches/{batch_id}/reconciliation/export")
def export_reconciliation(batch_id: UUID, principal: PrincipalDep) -> Response:
    if runtime_repository.cloud_enabled:
        if runtime_repository.get_batch(batch_id, principal.tenant_id) is None:
            raise HTTPException(status_code=404, detail="Batch not found")
        summary = reconciliation_service.build_from_records(
            batch_id,
            runtime_repository.list_records(batch_id, principal.tenant_id),
        )
    else:
        summary = reconciliation_service.build(batch_id, principal.tenant_id)
        if summary is None:
            raise HTTPException(status_code=404, detail="Batch not found")
    return Response(
        content=reconciliation_service.to_csv(summary),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{batch_id}-reconciliation.csv"'
        },
    )
