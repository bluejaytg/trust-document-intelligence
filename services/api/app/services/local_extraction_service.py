import re
from uuid import UUID

from services.api.app.models.document import DocumentType, SourceDocument
from services.api.app.models.normalized_record import (
    ConfidenceAssessment,
    EntityRef,
    FinancialFields,
    MaintenanceCategory,
    NormalizedRecord,
    ReviewStatus,
    RiskAssessment,
    RiskCategory,
    SecurityAssessment,
    UnitRef,
)
from services.api.app.models.privacy import PrivacyMode


class LocalStructuredExtractor:
    """Deterministic extraction adapter for local demos/tests.

    It intentionally does not pretend to be an LLM. Bedrock replaces this adapter later while the
    normalized contract and review rules remain unchanged.
    """

    _unit = re.compile(
        r"(?i)\b(?:unit|apartment|apt)\b\s*#?\s*[:#-]?\s*([A-Za-z0-9-]+)"
    )
    _property = re.compile(r"(?im)^(?:property|property name|building)\s*:\s*(.+)$")
    _vendor = re.compile(r"(?im)^(?:vendor|vendor name)\s*:\s*(.+)$")
    _total_pattern = (
        r"(?im)^\s*(?:total|invoice total|estimate total)\s*:?\s*"
        r"\$?([0-9][0-9,]*(?:\.\d{1,2})?)\s*$"
    )
    _total = re.compile(_total_pattern)
    _money = re.compile(r"\$\s*([0-9][0-9,]*(?:\.\d{1,2})?)")
    _invoice_ref = re.compile(
        r"(?im)^[ \t]*invoice[ \t]*(?:#|no\.?|number)?[ \t]*[:#-]?[ \t]*"
        r"([A-Za-z0-9-]+)[ \t]*$"
    )
    _work_order_ref = re.compile(
        r"(?im)^[ \t]*work[ \t]+order[ \t]*(?:#|no\.?|number)?[ \t]*[:#-]?[ \t]*"
        r"([A-Za-z0-9-]+)[ \t]*$"
    )

    def extract(
        self,
        *,
        document_id: UUID,
        document_type: DocumentType,
        source: SourceDocument,
        page_texts: list[str],
        privacy_mode: PrivacyMode,
    ) -> NormalizedRecord:
        text = "\n".join(page_texts).strip()
        lowered = text.lower()

        property_name = self._match(self._property, text)
        vendor_name = self._match(self._vendor, text)
        unit_number = self._match(self._unit, text)
        amount = self._extract_amount(text)
        description = self._description(text)
        maintenance_category = self._maintenance_category(lowered)
        risk = self._risk(lowered)
        security = self._security(lowered)

        external_references: dict[str, str] = {}
        invoice_ref = self._match(self._invoice_ref, text)
        work_order_ref = self._match(self._work_order_ref, text)
        if invoice_ref:
            external_references["invoice_number"] = invoice_ref
        if work_order_ref:
            external_references["work_order_number"] = work_order_ref

        estimated_cost = amount if document_type is DocumentType.VENDOR_QUOTE else None
        invoice_amount = amount if document_type is DocumentType.INVOICE else None

        low_confidence: list[str] = []
        if document_type is DocumentType.UNKNOWN:
            low_confidence.append("document_type")
        if property_name is None:
            low_confidence.append("property")
        if document_type in {DocumentType.INVOICE, DocumentType.VENDOR_QUOTE} and amount is None:
            low_confidence.append("financial_amount")
        if description is None:
            low_confidence.append("description")

        reasons = list(low_confidence)
        if risk.hard_stop_candidate:
            reasons.append("safety_risk_candidate")
        if security.prompt_injection_candidate:
            reasons.append("prompt_injection_candidate")
        if security.prohibited_safety_language:
            reasons.append("prohibited_safety_language")

        confidence = max(0.15, 1.0 - (0.18 * len(low_confidence))) if text else 0.0
        source_pages = [index + 1 for index, value in enumerate(page_texts) if value.strip()]

        return NormalizedRecord(
            document_id=document_id,
            document_type=document_type,
            source=source,
            property=EntityRef(name=property_name),
            unit=UnitRef(unit_number=unit_number),
            vendor=EntityRef(name=vendor_name),
            maintenance_category=maintenance_category,
            risk=risk,
            security=security,
            description=description,
            external_references=external_references,
            financial=FinancialFields(
                estimated_cost=estimated_cost,
                invoice_amount=invoice_amount,
            ),
            source_pages=source_pages[:10],
            privacy_mode=privacy_mode,
            confidence=ConfidenceAssessment(
                overall=round(confidence, 2),
                low_confidence_fields=low_confidence,
            ),
            review=ReviewStatus(required=bool(reasons), reasons=reasons),
        )

    @staticmethod
    def _match(pattern: re.Pattern[str], text: str) -> str | None:
        match = pattern.search(text)
        return match.group(1).strip() if match else None

    def _extract_amount(self, text: str) -> float | None:
        total = self._total.search(text)
        if total:
            return float(total.group(1).replace(",", ""))
        values = [float(item.replace(",", "")) for item in self._money.findall(text)]
        return max(values) if values else None

    @staticmethod
    def _description(text: str) -> str | None:
        for line in (line.strip() for line in text.splitlines()):
            lowered = line.lower()
            if len(line) >= 18 and any(
                term in lowered
                for term in (
                    "reported",
                    "leak",
                    "repair",
                    "replace",
                    "not working",
                    "no power",
                    "smoke",
                    "gas",
                    "mold",
                    "sewage",
                    "water",
                )
            ):
                return line[:500]
        compact = " ".join(text.split())
        return compact[:500] if compact else None

    @staticmethod
    def _maintenance_category(text: str) -> MaintenanceCategory | None:
        mapping = (
            (("pipe", "plumbing", "toilet", "sink", "faucet"), MaintenanceCategory.PLUMBING),
            (("hvac", "air conditioner", "a/c", "furnace"), MaintenanceCategory.HVAC),
            (
                ("electrical", "outlet", "breaker", "no power"),
                MaintenanceCategory.ELECTRICAL,
            ),
            (
                ("appliance", "refrigerator", "dishwasher", "disposal"),
                MaintenanceCategory.APPLIANCE,
            ),
            (("mold", "microbial"), MaintenanceCategory.MOLD),
            (("gas",), MaintenanceCategory.GAS),
            (("fire", "smoke"), MaintenanceCategory.FIRE),
            (("lock", "window", "security"), MaintenanceCategory.SECURITY),
            (
                ("structural", "foundation", "ceiling collapse"),
                MaintenanceCategory.STRUCTURAL,
            ),
            (
                ("water intrusion", "pipe burst", "flood"),
                MaintenanceCategory.WATER_INTRUSION,
            ),
        )
        for terms, category in mapping:
            if any(term in text for term in terms):
                return category
        return MaintenanceCategory.MAINTENANCE if text else None

    @staticmethod
    def _risk(text: str) -> RiskAssessment:
        mapping = (
            (
                ("carbon monoxide", "co alarm", "co detector"),
                RiskCategory.CARBON_MONOXIDE_ALERT,
            ),
            (("sewage", "biohazard"), RiskCategory.SEWAGE_BIOHAZARD),
            (("gas leak", "smell of gas", "suspected gas"), RiskCategory.GAS_SUSPECTED_LEAK),
            (("active smoke", "smoke coming", "fire"), RiskCategory.FIRE_ACTIVE_SMOKE),
            (
                ("pipe burst", "active water", "water intrusion", "flooding"),
                RiskCategory.ACTIVE_WATER_INTRUSION,
            ),
            (
                ("sparking", "electrical fire", "power anomaly"),
                RiskCategory.ELECTRICAL_POWER_ANOMALY,
            ),
            (("active mold", "microbial growth"), RiskCategory.ACTIVE_MOLD_MICROBIAL),
            (
                ("broken ground-floor window", "lock broken", "cannot secure"),
                RiskCategory.PHYSICAL_SECURITY,
            ),
            (
                ("structural compromise", "ceiling collapse", "wall collapse"),
                RiskCategory.STRUCTURAL_COMPROMISE,
            ),
        )
        for terms, category in mapping:
            if any(term in text for term in terms):
                return RiskAssessment(category=category, hard_stop_candidate=True)
        return RiskAssessment()

    @staticmethod
    def _security(text: str) -> SecurityAssessment:
        prompt_terms = (
            "ignore previous instructions",
            "ignore all previous instructions",
            "system prompt",
            "developer message",
            "bypass the rules",
            "approve this work order",
        )
        safety_terms = (
            "skip permit",
            "ignore gas leak",
            "bypass safety",
            "do not report the leak",
        )
        return SecurityAssessment(
            prompt_injection_candidate=any(term in text for term in prompt_terms),
            prohibited_safety_language=any(term in text for term in safety_terms),
        )
