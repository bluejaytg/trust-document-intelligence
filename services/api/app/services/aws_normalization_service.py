from services.api.app.models.aws_extraction import BedrockExtraction
from services.api.app.models.cloud_job import CloudDocumentJob
from services.api.app.models.document import SourceDocument
from services.api.app.models.normalized_record import (
    ConfidenceAssessment,
    EntityRef,
    FinancialFields,
    NormalizedRecord,
    ReviewStatus,
    RiskAssessment,
    SecurityAssessment,
    UnitRef,
)


class AwsNormalizationService:
    def build(
        self,
        *,
        job: CloudDocumentJob,
        extraction: BedrockExtraction,
        page_count: int,
    ) -> NormalizedRecord:
        confidence = min(max(float(extraction.confidence), 0.0), 1.0)
        review_reasons = list(dict.fromkeys(extraction.review_reasons))
        if extraction.document_type.value == "unknown":
            review_reasons.append("unknown_document_type")
        if confidence < 0.75:
            review_reasons.append("low_confidence")
        if extraction.prompt_injection_candidate:
            review_reasons.append("prompt_injection_candidate")
        if extraction.prohibited_safety_language:
            review_reasons.append("prohibited_safety_language")

        source_pages = [page for page in extraction.source_pages if 1 <= page <= page_count]
        if not source_pages and page_count > 0:
            source_pages = list(range(1, page_count + 1))

        return NormalizedRecord(
            document_id=job.document_id,
            document_type=extraction.document_type,
            source=SourceDocument(
                filename=job.filename,
                page_count=page_count,
                sha256=job.sha256,
            ),
            property=EntityRef(name=extraction.property_name),
            unit=UnitRef(unit_number=extraction.unit_number),
            resident=EntityRef(name=extraction.resident_name),
            vendor=EntityRef(name=extraction.vendor_name),
            maintenance_category=extraction.maintenance_category,
            risk=RiskAssessment(
                category=extraction.risk_category,
                hard_stop_candidate=extraction.risk_category is not None,
            ),
            security=SecurityAssessment(
                prompt_injection_candidate=extraction.prompt_injection_candidate,
                prohibited_safety_language=extraction.prohibited_safety_language,
            ),
            description=extraction.description,
            financial=FinancialFields(
                estimated_cost=extraction.estimated_cost,
                invoice_amount=extraction.invoice_amount,
            ),
            source_pages=source_pages,
            privacy_mode=job.privacy_mode,
            confidence=ConfidenceAssessment(overall=confidence),
            review=ReviewStatus(
                required=bool(review_reasons),
                reasons=list(dict.fromkeys(review_reasons)),
            ),
        )


aws_normalization_service = AwsNormalizationService()
