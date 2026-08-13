import re
from dataclasses import dataclass
from urllib.parse import unquote_plus
from uuid import UUID

from services.api.app.models.privacy import PrivacyMode


_SAFE_COMPONENT = re.compile(r"[^A-Za-z0-9._-]+")


@dataclass(frozen=True)
class PresignedUpload:
    url: str
    object_key: str
    required_headers: dict[str, str]


@dataclass(frozen=True)
class ObjectIdentity:
    tenant_id: str
    batch_id: UUID
    document_id: UUID
    filename: str


def safe_component(value: str, *, fallback: str) -> str:
    cleaned = _SAFE_COMPONENT.sub("-", value.strip()).strip(".-")
    return (cleaned or fallback)[:160]


def build_document_key(
    *, tenant_id: str, batch_id: UUID, document_id: UUID, filename: str
) -> str:
    tenant = safe_component(tenant_id, fallback="tenant")
    name = safe_component(filename, fallback="document.pdf")
    return f"tenants/{tenant}/batches/{batch_id}/documents/{document_id}/{name}"


def parse_document_key(object_key: str) -> ObjectIdentity:
    decoded = unquote_plus(object_key)
    parts = decoded.split("/", 6)
    if len(parts) != 7:
        raise ValueError("Unexpected document object key")
    if parts[0] != "tenants" or parts[2] != "batches" or parts[4] != "documents":
        raise ValueError("Unexpected document object key")
    return ObjectIdentity(
        tenant_id=parts[1],
        batch_id=UUID(parts[3]),
        document_id=UUID(parts[5]),
        filename=parts[6],
    )


class AwsS3ObjectStorage:
    def __init__(self, client, *, bucket: str, kms_key_arn: str) -> None:
        self.client = client
        self.bucket = bucket
        self.kms_key_arn = kms_key_arn

    def create_upload_url(
        self,
        *,
        tenant_id: str,
        batch_id: UUID,
        document_id: UUID,
        filename: str,
        privacy_mode: PrivacyMode,
        content_type: str = "application/pdf",
        expires_in: int = 900,
    ) -> PresignedUpload:
        key = build_document_key(
            tenant_id=tenant_id,
            batch_id=batch_id,
            document_id=document_id,
            filename=filename,
        )
        params = {
            "Bucket": self.bucket,
            "Key": key,
            "ContentType": content_type,
            "ServerSideEncryption": "aws:kms",
            "SSEKMSKeyId": self.kms_key_arn,
            "Metadata": {"privacy-mode": privacy_mode.value},
        }
        url = self.client.generate_presigned_url(
            "put_object",
            Params=params,
            ExpiresIn=expires_in,
            HttpMethod="PUT",
        )
        return PresignedUpload(
            url=url,
            object_key=key,
            required_headers={
                "Content-Type": content_type,
                "x-amz-server-side-encryption": "aws:kms",
                "x-amz-server-side-encryption-aws-kms-key-id": self.kms_key_arn,
                "x-amz-meta-privacy-mode": privacy_mode.value,
            },
        )
