import hashlib
import json
from datetime import UTC, datetime
from uuid import UUID, uuid4

from services.api.app.models.audit import AuditEvent
from services.api.app.services.runtime_repository import runtime_repository


class AuditService:
    """Hash-chained audit metadata for local and cloud API operations.

    Raw document text and PII are intentionally prohibited from event metadata.
    """

    def record(
        self,
        *,
        batch_id: UUID,
        event_type: str,
        actor_subject: str,
        document_id: UUID | None = None,
        metadata: dict[str, str | int | float | bool | None] | None = None,
        tenant_id: str | None = None,
    ) -> AuditEvent:
        if runtime_repository.cloud_enabled and tenant_id is None:
            raise RuntimeError("tenant_id is required for cloud audit events")

        metadata = metadata or {}
        effective_tenant = tenant_id or ""
        prior = runtime_repository.list_audit_events(batch_id, effective_tenant)
        previous_hash = prior[-1].event_hash if prior else None
        occurred_at = datetime.now(UTC)
        event_id = uuid4()
        canonical = json.dumps(
            {
                "event_id": str(event_id),
                "batch_id": str(batch_id),
                "document_id": str(document_id) if document_id else None,
                "event_type": event_type,
                "actor_subject": actor_subject,
                "occurred_at": occurred_at.isoformat(),
                "metadata": metadata,
                "previous_hash": previous_hash,
            },
            separators=(",", ":"),
            sort_keys=True,
        )
        event_hash = hashlib.sha256(canonical.encode()).hexdigest()
        event = AuditEvent(
            event_id=event_id,
            batch_id=batch_id,
            document_id=document_id,
            event_type=event_type,
            actor_subject=actor_subject,
            occurred_at=occurred_at,
            metadata=metadata,
            previous_hash=previous_hash,
            event_hash=event_hash,
        )
        runtime_repository.put_audit_event(effective_tenant, event)
        return event

    def list_for_batch(self, batch_id: UUID, *, tenant_id: str | None = None) -> list[AuditEvent]:
        if runtime_repository.cloud_enabled and tenant_id is None:
            raise RuntimeError("tenant_id is required for cloud audit events")
        return runtime_repository.list_audit_events(batch_id, tenant_id or "")

    def verify(self, batch_id: UUID, *, tenant_id: str | None = None) -> bool:
        events = self.list_for_batch(batch_id, tenant_id=tenant_id)
        previous_hash: str | None = None
        for event in events:
            if event.previous_hash != previous_hash:
                return False
            canonical = json.dumps(
                {
                    "event_id": str(event.event_id),
                    "batch_id": str(event.batch_id),
                    "document_id": str(event.document_id) if event.document_id else None,
                    "event_type": event.event_type,
                    "actor_subject": event.actor_subject,
                    "occurred_at": event.occurred_at.isoformat(),
                    "metadata": event.metadata,
                    "previous_hash": event.previous_hash,
                },
                separators=(",", ":"),
                sort_keys=True,
            )
            if hashlib.sha256(canonical.encode()).hexdigest() != event.event_hash:
                return False
            previous_hash = event.event_hash
        return True


audit_service = AuditService()
