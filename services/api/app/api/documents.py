from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from services.api.app.models.document import DocumentView
from services.api.app.security.auth import Principal, require_principal
from services.api.app.services.pipeline_service import pipeline_service
from services.api.app.services.runtime_repository import runtime_repository

router = APIRouter(tags=["documents"])
PrincipalDep = Annotated[Principal, Depends(require_principal)]
PdfUpload = Annotated[UploadFile, File()]


@router.post("/batches/{batch_id}/documents", response_model=DocumentView, status_code=201)
async def upload_document(
    batch_id: UUID,
    file: PdfUpload,
    principal: PrincipalDep,
) -> DocumentView:
    if runtime_repository.cloud_enabled:
        raise HTTPException(
            status_code=409,
            detail=(
                "Direct document upload is disabled in cloud mode; "
                "use the upload-intent endpoint"
            ),
        )
    return await pipeline_service.process_upload(
        batch_id=batch_id,
        upload=file,
        principal=principal,
    )
