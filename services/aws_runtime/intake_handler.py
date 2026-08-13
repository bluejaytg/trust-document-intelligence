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
            body = __import__("json").loads(record["body"])
            for s3_record in body.get("Records", []):
                _processor.start_from_s3_event(s3_record)
        except Exception:
            failures.append({"itemIdentifier": message_id})
    return {"batchItemFailures": failures}
