from services.api.app.integrations.aws.bedrock import AwsBedrockExtractor
from services.api.app.integrations.intelligence.base import StructuredExtraction


class BedrockIntelligenceProvider:
    """Thin adapter preserving today's Bedrock behavior behind the future gateway."""

    name = "bedrock"

    def __init__(self, extractor: AwsBedrockExtractor) -> None:
        self._extractor = extractor

    def extract(self, *, text: str, document_type: str) -> StructuredExtraction:
        return self._extractor.extract(text=text, document_type=document_type)
