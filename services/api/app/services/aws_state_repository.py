from datetime import UTC, datetime, timedelta
from uuid import UUID

from services.api.app.models.cloud_job import CloudDocumentJob, CloudJobState
from services.api.app.models.normalized_record import NormalizedRecord


class AwsStateRepository:
    def __init__(self, table, *, ttl_days: int = 14) -> None:
        self.table = table
        self.ttl_days = ttl_days

    @staticmethod
    def _pk(tenant_id: str) -> str:
        return f"TENANT#{tenant_id}"

    @staticmethod
    def _doc_sk(document_id: UUID) -> str:
        return f"DOC#{document_id}"

    def create_job_if_absent(self, job: CloudDocumentJob) -> bool:
        item = self._job_item(job)
        try:
            self.table.put_item(
                Item=item,
                ConditionExpression="attribute_not_exists(pk) AND attribute_not_exists(sk)",
            )
            return True
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            return False

    def claim_fingerprint(
        self, *, tenant_id: str, batch_id: UUID, sha256: str, document_id: UUID
    ) -> UUID | None:
        pk = f"TENANT#{tenant_id}#BATCH#{batch_id}"
        sk = f"HASH#{sha256}"
        try:
            self.table.put_item(
                Item={
                    "pk": pk,
                    "sk": sk,
                    "documentId": str(document_id),
                    "expiresAt": self._expires_at(),
                },
                ConditionExpression="attribute_not_exists(pk) AND attribute_not_exists(sk)",
            )
            return None
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            response = self.table.get_item(Key={"pk": pk, "sk": sk}, ConsistentRead=True)
            item = response.get("Item")
            return UUID(item["documentId"]) if item else None

    def update_job(
        self,
        job: CloudDocumentJob,
        *,
        expected_state: CloudJobState | None = None,
    ) -> None:
        kwargs = {
            "Item": self._job_item(job),
        }
        if expected_state is not None:
            kwargs["ConditionExpression"] = "#state = :expected"
            kwargs["ExpressionAttributeNames"] = {"#state": "state"}
            kwargs["ExpressionAttributeValues"] = {":expected": expected_state.value}
        self.table.put_item(**kwargs)

    def get_by_textract_job(self, job_id: str) -> CloudDocumentJob | None:
        response = self.table.query(
            IndexName="gsi1",
            KeyConditionExpression="gsi1pk = :pk",
            ExpressionAttributeValues={":pk": f"TEXTRACT#{job_id}"},
            Limit=1,
        )
        items = response.get("Items", [])
        return self._job_from_item(items[0]) if items else None

    def put_record(self, job: CloudDocumentJob, record: NormalizedRecord) -> None:
        self.table.put_item(
            Item={
                "pk": self._pk(job.tenant_id),
                "sk": f"RECORD#{job.document_id}",
                "entityType": "record",
                "batchId": str(job.batch_id),
                "documentId": str(job.document_id),
                "record": record.model_dump(mode="json"),
                "expiresAt": self._expires_at(),
            }
        )

    def _job_item(self, job: CloudDocumentJob) -> dict:
        item = {
            "pk": self._pk(job.tenant_id),
            "sk": self._doc_sk(job.document_id),
            "entityType": "document_job",
            "tenantId": job.tenant_id,
            "batchId": str(job.batch_id),
            "documentId": str(job.document_id),
            "bucket": job.bucket,
            "objectKey": job.object_key,
            "filename": job.filename,
            "privacyMode": job.privacy_mode.value,
            "state": job.state.value,
            "expiresAt": self._expires_at(),
            "updatedAt": datetime.now(UTC).isoformat(),
        }
        if job.sha256:
            item["sha256"] = job.sha256
        if job.textract_job_id:
            item["textractJobId"] = job.textract_job_id
            item["gsi1pk"] = f"TEXTRACT#{job.textract_job_id}"
            item["gsi1sk"] = f"TENANT#{job.tenant_id}#DOC#{job.document_id}"
        if job.duplicate_of:
            item["duplicateOf"] = str(job.duplicate_of)
        if job.failure_reason:
            item["failureReason"] = job.failure_reason[:500]
        return item

    @staticmethod
    def _job_from_item(item: dict) -> CloudDocumentJob:
        return CloudDocumentJob(
            tenant_id=item["tenantId"],
            batch_id=UUID(item["batchId"]),
            document_id=UUID(item["documentId"]),
            bucket=item["bucket"],
            object_key=item["objectKey"],
            filename=item["filename"],
            privacy_mode=item["privacyMode"],
            state=item["state"],
            sha256=item.get("sha256"),
            textract_job_id=item.get("textractJobId"),
            duplicate_of=UUID(item["duplicateOf"]) if item.get("duplicateOf") else None,
            failure_reason=item.get("failureReason"),
        )

    def _expires_at(self) -> int:
        return int((datetime.now(UTC) + timedelta(days=self.ttl_days)).timestamp())
