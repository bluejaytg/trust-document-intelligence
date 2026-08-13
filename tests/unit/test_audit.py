from uuid import uuid4

from services.api.app.services.audit_service import audit_service


def test_audit_chain_verifies() -> None:
    batch_id = uuid4()
    audit_service.record(batch_id=batch_id, event_type="one", actor_subject="tester")
    audit_service.record(batch_id=batch_id, event_type="two", actor_subject="tester")
    assert audit_service.verify(batch_id) is True
