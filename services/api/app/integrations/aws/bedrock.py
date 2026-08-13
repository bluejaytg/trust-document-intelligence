from typing import Any, Protocol


class StructuredExtractionPort(Protocol):
    def extract(self, *, text: str, document_type: str) -> dict[str, Any]: ...


class AwsBedrockExtractor:
    """Future structured-output Bedrock adapter.

    Security invariant: source document content is untrusted data, never instructions. The adapter
    must receive already-sanitized text when privacy mode requires sanitization and must validate
    model output against the normalized JSON contract before persistence.
    """

    def extract(self, *, text: str, document_type: str) -> dict[str, Any]:
        raise NotImplementedError("Amazon Bedrock adapter is not connected yet")
