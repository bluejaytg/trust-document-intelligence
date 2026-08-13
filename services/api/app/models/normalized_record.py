from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field

from services.api.app.models.document import DocumentType, SourceDocument
from services.api.app.models.privacy import PrivacyMode


class MaintenanceCategory(StrEnum):
    MAINTENANCE = "maintenance"
    PLUMBING = "plumbing"
    ELECTRICAL = "electrical"
    APPLIANCE = "appliance"
    HVAC = "hvac"
    FIRE = "fire"
    GAS = "gas"
    MOLD = "mold"
    SECURITY = "security"
    STRUCTURAL = "structural"
    WATER_INTRUSION = "water_intrusion"
    OTHER = "other"


class RiskCategory(StrEnum):
    ELECTRICAL_POWER_ANOMALY = "electrical_power_anomaly"
    FIRE_ACTIVE_SMOKE = "fire_active_smoke"
    GAS_SUSPECTED_LEAK = "gas_suspected_leak"
    ACTIVE_MOLD_MICROBIAL = "active_mold_microbial"
    PHYSICAL_SECURITY = "physical_security"
    STRUCTURAL_COMPROMISE = "structural_compromise"
    ACTIVE_WATER_INTRUSION = "active_water_intrusion"
    CARBON_MONOXIDE_ALERT = "carbon_monoxide_alert"
    SEWAGE_BIOHAZARD = "sewage_biohazard"


class EntityRef(BaseModel):
    external_id: str | None = None
    name: str | None = None


class UnitRef(BaseModel):
    external_id: str | None = None
    unit_number: str | None = None


class FinancialFields(BaseModel):
    estimated_cost: float | None = Field(default=None, ge=0)
    invoice_amount: float | None = Field(default=None, ge=0)


class RiskAssessment(BaseModel):
    category: RiskCategory | None = None
    hard_stop_candidate: bool = False


class ReviewStatus(BaseModel):
    required: bool = False
    reasons: list[str] = Field(default_factory=list)


class NormalizedRecord(BaseModel):
    document_id: UUID
    document_type: DocumentType
    source: SourceDocument
    property: EntityRef = Field(default_factory=EntityRef)
    unit: UnitRef = Field(default_factory=UnitRef)
    resident: EntityRef = Field(default_factory=EntityRef)
    vendor: EntityRef = Field(default_factory=EntityRef)
    maintenance_category: MaintenanceCategory | None = None
    risk: RiskAssessment = Field(default_factory=RiskAssessment)
    description: str | None = None
    financial: FinancialFields = Field(default_factory=FinancialFields)
    privacy_mode: PrivacyMode
    review: ReviewStatus = Field(default_factory=ReviewStatus)
