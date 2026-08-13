from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class AuditEvent(BaseModel):
    event_id: UUID
    batch_id: UUID
    document_id: UUID | None = None
    event_type: str
    actor_subject: str
    occurred_at: datetime
    metadata: dict[str, str | int | float | bool | None]
    previous_hash: str | None = None
    event_hash: str
