from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile

from services.api.app.models.document import DocumentView
from services.api.app.security.auth import Principal, require_principal
from services.api.app.services.pipeline_service import pipeline_service

router = APIRouter(tags=["documents"])
PrincipalDep = Annotated[Principal, Depends(require_principal)]
PdfUpload = Annotated[UploadFile, File()]


@router.post("/batches/{batch_id}/documents", response_model=DocumentView, status_code=201)
async def upload_document(
    batch_id: UUID,
    file: PdfUpload,
    principal: PrincipalDep,
) -> DocumentView:
    return await pipeline_service.process_upload(
        batch_id=batch_id,
        upload=file,
        principal=principal,
    )
