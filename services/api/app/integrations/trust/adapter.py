from typing import Any

from services.api.app.models.normalized_record import NormalizedRecord


class TrustHandoffAdapter:
    """Maps extracted records into a transport contract; never authorizes actions."""

    def build_payload(self, record: NormalizedRecord) -> dict[str, Any]:
        return {
            "source_system": "trust_document_intelligence",
            "document_id": str(record.document_id),
            "document_type": record.document_type.value,
            "property": record.property.model_dump(),
            "unit": record.unit.model_dump(),
            "vendor": record.vendor.model_dump(),
            "maintenance_category": (
                record.maintenance_category.value if record.maintenance_category else None
            ),
            "risk_candidate": record.risk.model_dump(mode="json"),
            "description": record.description,
            "financial": record.financial.model_dump(),
            "review": record.review.model_dump(),
        }
