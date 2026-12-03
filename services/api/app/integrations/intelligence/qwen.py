from services.api.app.integrations.intelligence.base import StructuredExtraction


class QwenIntelligenceProvider:
    """Future adapter for an approved Qwen/local OpenAI-compatible endpoint.

    This class is intentionally not wired into the runtime. It preserves the
    future integration point without adding network dependencies or changing
    the working Bedrock-backed demo.
    """

    name = "qwen"

    def __init__(self, *, base_url: str, model: str) -> None:
        self.base_url = base_url
        self.model = model

    def extract(self, *, text: str, document_type: str) -> StructuredExtraction:
        raise NotImplementedError(
            "Qwen provider is a parked scaffold. Implement and contract-test it before enabling."
        )
