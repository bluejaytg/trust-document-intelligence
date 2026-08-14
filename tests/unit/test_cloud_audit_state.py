from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

from services.api.app.models.audit import AuditEvent
from services.api.app.services.aws_state_repository import AwsStateRepository


class ConditionalCheckFailedException(Exception):
    pass


class FakeTable:
    def __init__(self) -> None:
        exceptions = SimpleNamespace(
            ConditionalCheckFailedException=ConditionalCheckFailedException
        )
        self.meta = SimpleNamespace(client=SimpleNamespace(exceptions=exceptions))
        self.items: dict[tuple[str, str], dict] = {}

    @staticmethod
    def _key(item: dict) -> tuple[str, str]:
        return item["pk"], item["sk"]

    def put_item(self, *, Item, **kwargs):
        self.items[self._key(Item)] = dict(Item)
        return {}

    def query(self, *, ExpressionAttributeValues, **kwargs):
        wanted = ExpressionAttributeValues[":pk"]
        return {
            "Items": [dict(item) for item in self.items.values() if item.get("pk") == wanted]
        }


def test_audit_events_are_tenant_scoped_and_ordered() -> None:
    state = AwsStateRepository(FakeTable())
    batch_id = uuid4()
    first = AuditEvent(
        event_id=uuid4(),
        batch_id=batch_id,
        event_type="batch_created",
        actor_subject="demo",
        occurred_at=datetime(2026, 8, 14, 18, 0, tzinfo=UTC),
        metadata={"privacy_mode": "sanitized"},
        previous_hash=None,
        event_hash="first",
    )
    second = AuditEvent(
        event_id=uuid4(),
        batch_id=batch_id,
        document_id=uuid4(),
        event_type="upload_intent_created",
        actor_subject="demo",
        occurred_at=datetime(2026, 8, 14, 18, 1, tzinfo=UTC),
        metadata={"content_type": "application/pdf"},
        previous_hash="first",
        event_hash="second",
    )

    state.put_audit_event(tenant_id="tenant-a", event=second)
    state.put_audit_event(tenant_id="tenant-a", event=first)

    events = state.list_audit_events(tenant_id="tenant-a", batch_id=batch_id)
    assert [event.event_hash for event in events] == ["first", "second"]
    assert state.list_audit_events(tenant_id="tenant-b", batch_id=batch_id) == []
