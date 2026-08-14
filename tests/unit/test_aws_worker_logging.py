import json
import logging
from types import SimpleNamespace

from services.aws_runtime import completion_handler, intake_handler


class _FailingIntakeProcessor:
    def start_from_s3_event(self, _record):
        raise RuntimeError("SECRET-PII-SHOULD-NOT-BE-LOGGED")


class _FailingCompletionProcessor:
    def complete_textract_message(self, _message, *, lease_owner):
        assert lease_owner == "req-123:msg-123"
        raise RuntimeError("SECRET-PII-SHOULD-NOT-BE-LOGGED")


def test_intake_worker_logs_safe_failure_metadata(monkeypatch, caplog):
    monkeypatch.setattr(intake_handler, "_processor", _FailingIntakeProcessor())
    caplog.set_level(logging.ERROR, logger=intake_handler.__name__)
    event = {
        "Records": [
            {
                "messageId": "msg-123",
                "body": json.dumps({"Records": [{"s3": {"bucket": {}, "object": {}}}]}),
            }
        ]
    }

    result = intake_handler.handler(event, SimpleNamespace(aws_request_id="req-123"))

    assert result == {"batchItemFailures": [{"itemIdentifier": "msg-123"}]}
    log_text = caplog.text
    assert "worker_failure worker=intake" in log_text
    assert "request_id=req-123" in log_text
    assert "message_id=msg-123" in log_text
    assert "error_type=RuntimeError" in log_text
    assert "SECRET-PII-SHOULD-NOT-BE-LOGGED" not in log_text


def test_completion_worker_logs_safe_failure_metadata(monkeypatch, caplog):
    monkeypatch.setattr(completion_handler, "_processor", _FailingCompletionProcessor())
    caplog.set_level(logging.ERROR, logger=completion_handler.__name__)
    event = {
        "Records": [
            {
                "messageId": "msg-123",
                "body": json.dumps({"JobId": "job-123", "Status": "SUCCEEDED"}),
            }
        ]
    }

    result = completion_handler.handler(event, SimpleNamespace(aws_request_id="req-123"))

    assert result == {"batchItemFailures": [{"itemIdentifier": "msg-123"}]}
    log_text = caplog.text
    assert "worker_failure worker=completion" in log_text
    assert "request_id=req-123" in log_text
    assert "message_id=msg-123" in log_text
    assert "error_type=RuntimeError" in log_text
    assert "SECRET-PII-SHOULD-NOT-BE-LOGGED" not in log_text
