import hashlib
import json
from urllib.parse import unquote_plus

from services.api.app.integrations.aws.s3 import parse_document_key
from services.api.app.models.cloud_job import CloudDocumentJob, CloudJobState
from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.accounts_payable_extraction_service import (
    AccountsPayableExtractionService,
)
from services.api.app.services.aws_normalization_service import aws_normalization_service
from services.api.app.services.classification_service import DocumentClassificationService

_TERMINAL_STATES = {
    CloudJobState.DUPLICATE,
    CloudJobState.REVIEW_REQUIRED,
    CloudJobState.COMPLETED,
    CloudJobState.FAILED,
}


class ProcessingLeaseBusy(RuntimeError):
    pass


def _textract_client_request_token(*, bucket: str, object_key: str, sha256: str) -> str:
    """Return a stable Textract token scoped to one object version.

    Textract only permits a ClientRequestToken to be reused when every request
    parameter is identical. Content hashes alone are therefore too broad: the
    same PDF can legitimately be uploaded under a different S3 key. Scoping the
    token to bucket, key, and content hash preserves retry idempotency without
    creating collisions across distinct document uploads.
    """
    material = f"{bucket}\0{object_key}\0{sha256}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


class AwsDocumentProcessor:
    def __init__(
        self,
        *,
        s3_client,
        textract,
        sanitizer,
        extractor,
        state,
        max_document_bytes: int,
    ) -> None:
        self.s3 = s3_client
        self.textract = textract
        self.sanitizer = sanitizer
        self.extractor = extractor
        self.state = state
        self.max_document_bytes = max_document_bytes
        self.classifier = DocumentClassificationService()
        self.ap_extractor = AccountsPayableExtractionService()

    def start_from_s3_event(self, s3_record: dict) -> None:
        bucket = s3_record["s3"]["bucket"]["name"]
        object_key = unquote_plus(s3_record["s3"]["object"]["key"])
        identity = parse_document_key(object_key)
        head = self.s3.head_object(Bucket=bucket, Key=object_key)
        size = int(head["ContentLength"])
        if size <= 0 or size > self.max_document_bytes:
            raise ValueError("Uploaded document is outside configured size limits")
        if head.get("ContentType") not in {None, "application/pdf"}:
            raise ValueError("Only application/pdf uploads are accepted")

        body = self.s3.get_object(Bucket=bucket, Key=object_key)["Body"].read()
        if not body.startswith(b"%PDF-"):
            raise ValueError("Object content is not a PDF")
        sha256 = hashlib.sha256(body).hexdigest()

        privacy_mode = PrivacyMode(
            head.get("Metadata", {}).get("privacy-mode", PrivacyMode.SANITIZED.value)
        )
        job = CloudDocumentJob(
            tenant_id=identity.tenant_id,
            batch_id=identity.batch_id,
            document_id=identity.document_id,
            bucket=bucket,
            object_key=object_key,
            filename=identity.filename,
            privacy_mode=privacy_mode,
            sha256=sha256,
        )
        if not self.state.create_job_if_absent(job):
            existing = self.state.get_job(
                tenant_id=identity.tenant_id,
                document_id=identity.document_id,
            )
            if existing is None:
                raise RuntimeError("Document job disappeared during idempotent retry")
            if existing.state is not CloudJobState.UPLOADED:
                return
            job = existing
            job.sha256 = sha256

        duplicate_of = self.state.claim_fingerprint(
            tenant_id=job.tenant_id,
            batch_id=job.batch_id,
            sha256=sha256,
            document_id=job.document_id,
        )
        if duplicate_of:
            job.state = CloudJobState.DUPLICATE
            job.duplicate_of = duplicate_of
            self.state.update_job(job)
            return

        textract_job_id = self.textract.start(
            bucket=bucket,
            object_key=job.object_key,
            client_request_token=_textract_client_request_token(
                bucket=bucket,
                object_key=job.object_key,
                sha256=sha256,
            ),
            job_tag=str(job.document_id),
        )
        job.textract_job_id = textract_job_id
        job.state = CloudJobState.TEXTRACT_STARTED
        self.state.update_job(job)

    def complete_textract_message(self, message: dict, *, lease_owner: str) -> None:
        job_id = message.get("JobId")
        if not job_id:
            raise ValueError("Textract completion message missing JobId")
        job = self.state.get_by_textract_job(job_id)
        if job is None:
            raise ValueError("Unknown Textract job")
        if job.state in _TERMINAL_STATES:
            return

        status = message.get("Status")
        if status != "SUCCEEDED":
            job.state = CloudJobState.FAILED
            job.failure_reason = f"textract_status:{status}"
            self.state.update_job(job)
            return

        if not self.state.try_acquire_processing_lease(job, owner=lease_owner):
            raise ProcessingLeaseBusy("Document completion is already being processed")

        try:
            page_texts = self.textract.get_page_texts(job_id)
            self.state.update_processing_stage(
                job,
                state=CloudJobState.SANITIZING,
                owner=lease_owner,
            )
            sanitized_pages = [
                self.sanitizer.sanitize(page, job.privacy_mode).text for page in page_texts
            ]
            combined = "\n\n".join(sanitized_pages).strip()
            if not combined:
                job.state = CloudJobState.REVIEW_REQUIRED
                job.failure_reason = "no_text_extracted"
                self.state.update_job(job)
                return

            document_type = self.classifier.classify(combined)
            self.state.update_processing_stage(
                job,
                state=CloudJobState.EXTRACTING,
                owner=lease_owner,
            )
            extraction = self.extractor.extract(
                text=combined,
                document_type=document_type.value,
            )
            record = aws_normalization_service.build(
                job=job,
                extraction=extraction,
                page_count=len(page_texts),
            )
            # Keep local and cloud behavior aligned. The deterministic classifier
            # owns the record type, then sanitized page text enriches vendor data.
            record.document_type = document_type
            record = self.ap_extractor.enrich(record, sanitized_pages)
            self.state.put_record(job, record)
            job.state = (
                CloudJobState.REVIEW_REQUIRED
                if record.review.required
                else CloudJobState.COMPLETED
            )
            self.state.update_job(job)
        except Exception:
            self.state.release_processing_lease(job, owner=lease_owner)
            raise


def parse_sqs_body(body: str) -> dict:
    payload = json.loads(body)
    if "Message" in payload:
        return json.loads(payload["Message"])
    return payload
