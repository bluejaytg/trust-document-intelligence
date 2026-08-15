from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from services.api.app.config import settings
from services.api.app.integrations.aws.s3 import AwsS3ObjectStorage
from services.api.app.security.auth import Principal, require_principal
from services.api.app.services.audit_service import audit_service
from services.api.app.services.runtime_repository import runtime_repository

router = APIRouter(prefix="/batches", tags=["uploads"])
PrincipalDependency = Annotated[Principal, Depends(require_principal)]


class UploadIntentRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=160)
    content_type: str = "application/pdf"


class UploadIntentResponse(BaseModel):
    document_id: UUID
    object_key: str
    upload_url: str
    required_headers: dict[str, str]
    expires_in_seconds: int


def _create_s3_client():
    import boto3
    from botocore.config import Config

    # SSE-KMS presigned PUTs must use AWS Signature Version 4. In us-east-1,
    # botocore can otherwise generate a legacy S3 presign that S3 rejects with HTTP 400.
    return boto3.client(
        "s3",
        region_name=settings.aws_region,
        config=Config(signature_version="s3v4"),
    )


@router.post("/{batch_id}/uploads", response_model=UploadIntentResponse)
def create_upload_intent(
    batch_id: UUID,
    payload: UploadIntentRequest,
    principal: PrincipalDependency,
) -> UploadIntentResponse:
    batch = runtime_repository.get_batch(batch_id, principal.tenant_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="Batch not found")
    if payload.content_type != "application/pdf" or not payload.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="Only PDF uploads are accepted")
    if not settings.aws_processing_enabled:
        raise HTTPException(status_code=503, detail="AWS document processing is not enabled")
    if not settings.document_bucket or not settings.document_kms_key_arn:
        raise HTTPException(status_code=503, detail="AWS upload storage is not configured")

    document_id = uuid4()
    storage = AwsS3ObjectStorage(
        _create_s3_client(),
        bucket=settings.document_bucket,
        kms_key_arn=settings.document_kms_key_arn,
    )
    intent = storage.create_upload_url(
        tenant_id=principal.tenant_id,
        batch_id=batch_id,
        document_id=document_id,
        filename=payload.filename,
        privacy_mode=batch.privacy_mode,
        content_type=payload.content_type,
    )
    audit_service.record(
        batch_id=batch_id,
        document_id=document_id,
        event_type="upload_intent_created",
        actor_subject=principal.subject,
        metadata={"content_type": payload.content_type},
        tenant_id=principal.tenant_id,
    )
    return UploadIntentResponse(
        document_id=document_id,
        object_key=intent.object_key,
        upload_url=intent.url,
        required_headers=intent.required_headers,
        expires_in_seconds=900,
    )
