from pydantic import BaseModel, ConfigDict, Field

from services.api.app.models.document import DocumentType
from services.api.app.models.normalized_record import MaintenanceCategory, RiskCategory


class BedrockExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_type: DocumentType
    property_name: str | None = None
    unit_number: str | None = None
    resident_name: str | None = None
    vendor_name: str | None = None
    maintenance_category: MaintenanceCategory | None = None
    risk_category: RiskCategory | None = None
    description: str | None = None
    estimated_cost: float | None = None
    invoice_amount: float | None = None
    source_pages: list[int] = Field(default_factory=list)
    confidence: float = 0.0
    review_reasons: list[str] = Field(default_factory=list)
    prompt_injection_candidate: bool = False
    prohibited_safety_language: bool = False
