import json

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
            "resident_name": None,
            "vendor_name": "ABC Plumbing",
            "maintenance_category": "plumbing",
            "risk_category": None,
            "description": "Leaking supply line.",
            "estimated_cost": None,
            "invoice_amount": 450.0,
            "source_pages": [1],
            "confidence": 0.94,
            "review_reasons": [],
            "prompt_injection_candidate": False,
            "prohibited_safety_language": False,
        }
        return {"output": {"message": {"content": [{"text": json.dumps(payload)}]}}}


def _assert_no_multi_type(node) -> None:
    if isinstance(node, dict):
        assert not isinstance(node.get("type"), list)
        for value in node.values():
            _assert_no_multi_type(value)
    elif isinstance(node, list):
        for value in node:
            _assert_no_multi_type(value)


def test_bedrock_uses_schema_constrained_output() -> None:
    client = FakeBedrock()
    extraction = AwsBedrockExtractor(client, model_id="model-id").extract(
        text="Invoice content", document_type="invoice"
    )
    assert extraction.invoice_amount == 450.0
    assert client.request["outputConfig"]["textFormat"]["type"] == "json_schema"
    assert "BEGIN_UNTRUSTED_DOCUMENT" in client.request["messages"][0]["content"][0]["text"]

    schema_json = client.request["outputConfig"]["textFormat"]["structure"]["jsonSchema"]["schema"]
    schema = json.loads(schema_json)
    document_type = schema["properties"]["document_type"]
    document_types = set(document_type["enum"])
    assert document_type["type"] == "string"
    assert {"receipt", "vendor_statement"}.issubset(document_types)


def test_bedrock_schema_uses_anyof_for_nullable_fields() -> None:
    client = FakeBedrock()
    AwsBedrockExtractor(client, model_id="model-id").extract(
        text="Invoice content", document_type="invoice"
    )

    schema_json = client.request["outputConfig"]["textFormat"]["structure"]["jsonSchema"]["schema"]
    schema = json.loads(schema_json)
    properties = schema["properties"]

    assert properties["property_name"]["anyOf"] == [
        {"type": "string"},
        {"type": "null"},
    ]
    assert properties["invoice_amount"]["anyOf"] == [
        {"type": "number"},
        {"type": "null"},
    ]
    assert properties["maintenance_category"]["anyOf"][1] == {"type": "null"}
    assert properties["risk_category"]["anyOf"][1] == {"type": "null"}
    _assert_no_multi_type(schema)
