from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field

from services.api.app.models.accounts_payable import APDocumentData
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


class SecurityAssessment(BaseModel):
    prompt_injection_candidate: bool = False
    prohibited_safety_language: bool = False


class ConfidenceAssessment(BaseModel):
    overall: float = Field(default=0.0, ge=0, le=1)
    low_confidence_fields: list[str] = Field(default_factory=list)


class ReviewStatus(BaseModel):
    required: bool = False
    reasons: list[str] = Field(default_factory=list)
    human_reviewed: bool = False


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
    security: SecurityAssessment = Field(default_factory=SecurityAssessment)
    description: str | None = None
    external_references: dict[str, str] = Field(default_factory=dict)
    financial: FinancialFields = Field(default_factory=FinancialFields)
    accounts_payable: APDocumentData = Field(default_factory=APDocumentData)
    source_pages: list[int] = Field(default_factory=list)
    privacy_mode: PrivacyMode
    confidence: ConfidenceAssessment = Field(default_factory=ConfidenceAssessment)
    review: ReviewStatus = Field(default_factory=ReviewStatus)


class RecordPatch(BaseModel):
    property_name: str | None = None
    unit_number: str | None = None
    vendor_name: str | None = None
    description: str | None = None
    estimated_cost: float | None = Field(default=None, ge=0)
    invoice_amount: float | None = Field(default=None, ge=0)
    maintenance_category: MaintenanceCategory | None = None
    mark_reviewed: bool = False
