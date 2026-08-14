import logging
import traceback

from services.api.app.services.aws_document_processor import parse_sqs_body
from services.aws_runtime.dependencies import build_processor

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

_processor = None


def _safe_error_metadata(exc: Exception) -> tuple[str | None, str | None, str]:
    response = getattr(exc, "response", None)
    error_code = None
    if isinstance(response, dict):
        error = response.get("Error")
        if isinstance(error, dict):
            error_code = error.get("Code")
    operation = getattr(exc, "operation_name", None)
    frames = traceback.extract_tb(exc.__traceback__)
    if frames:
        frame = frames[-1]
        location = f"{frame.filename.rsplit('/', 1)[-1]}:{frame.lineno}:{frame.name}"
    else:
        location = "unknown"
    return operation, error_code, location


def handler(event, context):
    global _processor
    if _processor is None:
        _processor = build_processor()
    failures = []
    request_id = getattr(context, "aws_request_id", "unknown-request")
    for record in event.get("Records", []):
        message_id = record.get("messageId", "unknown")
        try:
            _processor.complete_textract_message(
                parse_sqs_body(record["body"]),
                lease_owner=f"{request_id}:{message_id}",
            )
        except Exception as exc:
            operation, error_code, location = _safe_error_metadata(exc)
            logger.error(
                "worker_failure worker=completion request_id=%s message_id=%s "
                "error_type=%s aws_operation=%s aws_error_code=%s location=%s",
                request_id,
                message_id,
                type(exc).__name__,
                operation or "none",
                error_code or "none",
                location,
            )
            failures.append({"itemIdentifier": message_id})
    return {"batchItemFailures": failures}
