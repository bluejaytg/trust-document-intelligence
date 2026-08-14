import json
import logging

import pytest

from services.api.app.integrations.aws.bedrock import AwsBedrockExtractor


class FakeBedrock:
    def __init__(self):
        self.request = None

    def converse(self, **kwargs):
        self.request = kwargs
        payload = {
            "document_type": "invoice",
            "property_name": "Oak Ridge",
            "unit_number": "204",
            "vendor_name": "ABC Plumbing",
            "maintenance_category": "plumbing",
            "description": "Leaking supply line.",
            "invoice_amount": 450.0,
            "source_pages": [1],
            "confidence": 0.94,
            "prompt_injection_candidate": False,
            "prohibited_safety_language": False,
        }
        return {"output": {"message": {"content": [{"text": json.dumps(payload)}]}}}


class FakeValidationError(Exception):
    operation_name = "Converse"
    response = {
        "Error": {
            "Code": "ValidationException",
            "Message": "JSON schema includes secret-customer-name and is invalid",
        }
    }


class FailingBedrock:
    def converse(self, **kwargs):
        raise FakeValidationError


def _assert_no_schema_composition(node) -> None:
    if isinstance(node, dict):
        assert "anyOf" not in node
        assert "allOf" not in node
        for value in node.values():
            _assert_no_schema_composition(value)
    elif isinstance(node, list):
        for value in node:
            _assert_no_schema_composition(value)


def test_bedrock_uses_schema_constrained_output() -> None:
    client = FakeBedrock()
    extraction = AwsBedrockExtractor(client, model_id="model-id").extract(
        text="Invoice content", document_type="invoice"
    )
    assert extraction.invoice_amount == 450.0
    assert extraction.resident_name is None
    assert extraction.risk_category is None
    assert extraction.estimated_cost is None
    assert client.request["outputConfig"]["textFormat"]["type"] == "json_schema"
    assert "BEGIN_UNTRUSTED_DOCUMENT" in client.request["messages"][0]["content"][0]["text"]
    assert "human-review routing" in client.request["system"][0]["text"]

    schema_json = client.request["outputConfig"]["textFormat"]["structure"]["jsonSchema"]["schema"]
    schema = json.loads(schema_json)
    document_type = schema["properties"]["document_type"]
    document_types = set(document_type["enum"])
    assert document_type["type"] == "string"
    assert {"receipt", "vendor_statement"}.issubset(document_types)
    assert "review_reasons" not in schema["properties"]


def test_bedrock_schema_omits_nullable_composition() -> None:
    client = FakeBedrock()
    AwsBedrockExtractor(client, model_id="model-id").extract(
        text="Invoice content", document_type="invoice"
    )

    schema_json = client.request["outputConfig"]["textFormat"]["structure"]["jsonSchema"]["schema"]
    schema = json.loads(schema_json)
    properties = schema["properties"]

    assert properties["property_name"] == {"type": "string"}
    assert properties["invoice_amount"] == {"type": "number"}
    assert "property_name" not in schema["required"]
    assert "invoice_amount" not in schema["required"]
    assert set(schema["required"]) == {
        "document_type",
        "source_pages",
        "confidence",
        "prompt_injection_candidate",
        "prohibited_safety_language",
    }
    _assert_no_schema_composition(schema)


def test_bedrock_validation_logging_is_classified_and_safe(caplog) -> None:
    extractor = AwsBedrockExtractor(FailingBedrock(), model_id="model-id")

    with caplog.at_level(logging.ERROR):
        with pytest.raises(FakeValidationError):
            extractor.extract(text="private document text", document_type="invoice")

    assert "bedrock_validation failure_class=schema" in caplog.text
    assert "secret-customer-name" not in caplog.text
    assert "private document text" not in caplog.text
