from services.api.app.services.aws_document_processor import parse_sqs_body
from services.aws_runtime.dependencies import build_processor

_processor = None


def handler(event, context):
    global _processor
    if _processor is None:
        _processor = build_processor()
    failures = []
    for record in event.get("Records", []):
        message_id = record.get("messageId", "unknown")
        try:
            _processor.complete_textract_message(parse_sqs_body(record["body"]))
        except Exception:
            failures.append({"itemIdentifier": message_id})
    return {"batchItemFailures": failures}
