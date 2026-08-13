from uuid import uuid4

from services.api.app.integrations.aws.s3 import build_document_key, parse_document_key


def test_document_key_round_trip() -> None:
    batch_id = uuid4()
    document_id = uuid4()
    key = build_document_key(
        tenant_id="demo tenant",
        batch_id=batch_id,
        document_id=document_id,
        filename="Quote #4.pdf",
    )
    identity = parse_document_key(key)
    assert identity.tenant_id == "demo-tenant"
    assert identity.batch_id == batch_id
    assert identity.document_id == document_id
    assert identity.filename == "Quote-4.pdf"
