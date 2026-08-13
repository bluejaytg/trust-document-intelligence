from typing import Any, Protocol


class StructuredExtractionPort(Protocol):
    def extract(self, *, text: str, document_type: str) -> dict[str, Any]: ...


class AwsBedrockExtractor:
    def extract(self, *, text: str, document_type: str) -> dict[str, Any]:
        raise NotImplementedError("Amazon Bedrock adapter is not connected yet")
