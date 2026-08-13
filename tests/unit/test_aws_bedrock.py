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
    document_types = set(schema["properties"]["document_type"]["enum"])
    assert {"receipt", "vendor_statement"}.issubset(document_types)
