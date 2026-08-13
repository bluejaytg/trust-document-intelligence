from typing import Protocol


class ObjectStoragePort(Protocol):
    def create_upload_url(self, *, object_key: str, content_type: str) -> str: ...


class AwsS3ObjectStorage:
    """Production adapter placeholder. Configure with boto3 in the AWS milestone."""

    def create_upload_url(self, *, object_key: str, content_type: str) -> str:
        raise NotImplementedError("AWS S3 adapter is not connected yet")
