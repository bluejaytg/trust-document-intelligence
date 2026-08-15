from services.api.app.integrations.intelligence.bedrock import BedrockIntelligenceProvider
from services.api.app.integrations.intelligence.router import (
    IntelligenceProviderSettings,
    validate_provider_settings,
)
from services.api.app.models.aws_extraction import BedrockExtraction
from services.api.app.models.document import DocumentType


class FakeBedrockExtractor:
    def extract(self, *, text: str, document_type: str) -> BedrockExtraction:
        return BedrockExtraction(
            document_type=DocumentType(document_type),
            description=text,
            source_pages=[1],
            confidence=0.99,
        )


def test_bedrock_provider_preserves_existing_extraction_contract() -> None:
    provider = BedrockIntelligenceProvider(FakeBedrockExtractor())

    result = provider.extract(text="synthetic invoice", document_type="invoice")

    assert provider.name == "bedrock"
    assert result.document_type is DocumentType.INVOICE
    assert result.description == "synthetic invoice"
    assert result.source_pages == [1]


def test_bedrock_is_default_parked_provider() -> None:
    settings = IntelligenceProviderSettings()

    assert settings.provider == "bedrock"
    validate_provider_settings(settings)


def test_qwen_selection_requires_endpoint_configuration() -> None:
    settings = IntelligenceProviderSettings(provider="qwen")

    try:
        validate_provider_settings(settings)
    except ValueError as exc:
        assert "qwen_base_url" in str(exc)
    else:
        raise AssertionError("Qwen settings should fail closed without endpoint configuration")
