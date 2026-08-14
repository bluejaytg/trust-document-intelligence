import json
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import UUID

from services.api.app.models.audit import AuditEvent
from services.api.app.models.batch import Batch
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
    def _batch_sk(batch_id: UUID) -> str:
        return f"BATCH#{batch_id}"

    @staticmethod
    def _doc_sk(document_id: UUID) -> str:
        return f"DOC#{document_id}"

    @staticmethod
    def _record_sk(document_id: UUID) -> str:
        return f"RECORD#{document_id}"

    @staticmethod
    def _audit_sk(batch_id: UUID, event: AuditEvent) -> str:
        return f"AUDIT#{batch_id}#{event.occurred_at.isoformat()}#{event.event_id}"

    def put_batch(self, batch: Batch) -> None:
        self.table.put_item(
            Item={
                "pk": self._pk(batch.tenant_id),
                "sk": self._batch_sk(batch.batch_id),
                "entityType": "batch",
                "tenantId": batch.tenant_id,
                "batchId": str(batch.batch_id),
                "privacyMode": batch.privacy_mode.value,
                "createdAt": batch.created_at.isoformat(),
                "expiresAt": self._expires_at(),
            }
        )

    def get_batch(self, *, tenant_id: str, batch_id: UUID) -> Batch | None:
        response = self.table.get_item(
            Key={"pk": self._pk(tenant_id), "sk": self._batch_sk(batch_id)},
            ConsistentRead=True,
        )
        item = response.get("Item")
        if not item:
            return None
        return Batch(
            batch_id=UUID(item["batchId"]),
            tenant_id=item["tenantId"],
            privacy_mode=item["privacyMode"],
            created_at=item["createdAt"],
        )

    def create_job_if_absent(self, job: CloudDocumentJob) -> bool:
        try:
            self.table.put_item(
                Item=self._job_item(job),
                ConditionExpression="attribute_not_exists(pk) AND attribute_not_exists(sk)",
            )
            return True
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            return False

    def get_job(self, *, tenant_id: str, document_id: UUID) -> CloudDocumentJob | None:
        response = self.table.get_item(
            Key={"pk": self._pk(tenant_id), "sk": self._doc_sk(document_id)},
            ConsistentRead=True,
        )
        item = response.get("Item")
        return self._job_from_item(item) if item else None

    def list_jobs_for_batch(
        self, *, tenant_id: str, batch_id: UUID
    ) -> list[CloudDocumentJob]:
        return [
            self._job_from_item(item)
            for item in self._query_tenant_items(tenant_id)
            if item.get("entityType") == "document_job" and item.get("batchId") == str(batch_id)
        ]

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
            if not item:
                return None
            existing = UUID(item["documentId"])
            return None if existing == document_id else existing

    def update_job(self, job: CloudDocumentJob) -> None:
        self.table.put_item(Item=self._job_item(job))

    def try_acquire_processing_lease(
        self,
        job: CloudDocumentJob,
        *,
        owner: str,
        lease_seconds: int = 600,
    ) -> bool:
        now = int(datetime.now(UTC).timestamp())
        lease_until = now + lease_seconds
        try:
            self.table.update_item(
                Key={"pk": self._pk(job.tenant_id), "sk": self._doc_sk(job.document_id)},
                UpdateExpression=(
                    "SET leaseOwner = :owner, leaseUntil = :until, updatedAt = :updated"
                ),
                ConditionExpression=(
                    "#state IN (:textract, :sanitizing, :extracting) AND "
                    "(attribute_not_exists(leaseUntil) OR leaseUntil < :now)"
                ),
                ExpressionAttributeNames={"#state": "state"},
                ExpressionAttributeValues={
                    ":owner": owner,
                    ":until": lease_until,
                    ":updated": datetime.now(UTC).isoformat(),
                    ":now": now,
                    ":textract": CloudJobState.TEXTRACT_STARTED.value,
                    ":sanitizing": CloudJobState.SANITIZING.value,
                    ":extracting": CloudJobState.EXTRACTING.value,
                },
            )
            return True
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            return False

    def update_processing_stage(
        self,
        job: CloudDocumentJob,
        *,
        state: CloudJobState,
        owner: str,
    ) -> None:
        self.table.update_item(
            Key={"pk": self._pk(job.tenant_id), "sk": self._doc_sk(job.document_id)},
            UpdateExpression="SET #state = :state, updatedAt = :updated",
            ConditionExpression="leaseOwner = :owner",
            ExpressionAttributeNames={"#state": "state"},
            ExpressionAttributeValues={
                ":state": state.value,
                ":updated": datetime.now(UTC).isoformat(),
                ":owner": owner,
            },
        )
        job.state = state

    def release_processing_lease(self, job: CloudDocumentJob, *, owner: str) -> None:
        try:
            self.table.update_item(
                Key={"pk": self._pk(job.tenant_id), "sk": self._doc_sk(job.document_id)},
                UpdateExpression="REMOVE leaseOwner, leaseUntil",
                ConditionExpression="leaseOwner = :owner",
                ExpressionAttributeValues={":owner": owner},
            )
        except self.table.meta.client.exceptions.ConditionalCheckFailedException:
            return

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
        record_payload = json.loads(record.model_dump_json(), parse_float=Decimal)
        self.table.put_item(
            Item={
                "pk": self._pk(job.tenant_id),
                "sk": self._record_sk(job.document_id),
                "entityType": "record",
                "tenantId": job.tenant_id,
                "batchId": str(job.batch_id),
                "documentId": str(job.document_id),
                "record": record_payload,
                "expiresAt": self._expires_at(),
            }
        )

    def get_record(self, *, tenant_id: str, document_id: UUID) -> NormalizedRecord | None:
        response = self.table.get_item(
            Key={"pk": self._pk(tenant_id), "sk": self._record_sk(document_id)},
            ConsistentRead=True,
        )
        item = response.get("Item")
        if not item:
            return None
        return NormalizedRecord.model_validate(item["record"])

    def list_records_for_batch(
        self, *, tenant_id: str, batch_id: UUID
    ) -> list[NormalizedRecord]:
        return [
            NormalizedRecord.model_validate(item["record"])
            for item in self._query_tenant_items(tenant_id)
            if item.get("entityType") == "record" and item.get("batchId") == str(batch_id)
        ]

    def put_audit_event(self, *, tenant_id: str, event: AuditEvent) -> None:
        event_payload = json.loads(event.model_dump_json(), parse_float=Decimal)
        self.table.put_item(
            Item={
                "pk": self._pk(tenant_id),
                "sk": self._audit_sk(event.batch_id, event),
                "entityType": "audit_event",
                "tenantId": tenant_id,
                "batchId": str(event.batch_id),
                "event": event_payload,
                "expiresAt": self._expires_at(),
            }
        )

    def list_audit_events(self, *, tenant_id: str, batch_id: UUID) -> list[AuditEvent]:
        events = [
            AuditEvent.model_validate(item["event"])
            for item in self._query_tenant_items(tenant_id)
            if item.get("entityType") == "audit_event"
            and item.get("batchId") == str(batch_id)
        ]
        return sorted(events, key=lambda event: event.occurred_at)

    def _query_tenant_items(self, tenant_id: str) -> list[dict]:
        items: list[dict] = []
        kwargs = {
            "KeyConditionExpression": "pk = :pk",
            "ExpressionAttributeValues": {":pk": self._pk(tenant_id)},
            "ConsistentRead": True,
        }
        while True:
            response = self.table.query(**kwargs)
            items.extend(response.get("Items", []))
            last_key = response.get("LastEvaluatedKey")
            if not last_key:
                return items
            kwargs["ExclusiveStartKey"] = last_key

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
