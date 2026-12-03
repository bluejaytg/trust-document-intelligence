from dataclasses import dataclass
from typing import Literal

ProviderName = Literal["bedrock", "qwen"]


@dataclass(frozen=True)
class IntelligenceProviderSettings:
    """Future provider configuration; not consumed by the live runtime yet."""

    provider: ProviderName = "bedrock"
    qwen_base_url: str | None = None
    qwen_model: str | None = None


def validate_provider_settings(settings: IntelligenceProviderSettings) -> None:
    """Fail closed when a future Qwen provider is selected without its endpoint config."""
    if settings.provider == "qwen" and (
        not settings.qwen_base_url or not settings.qwen_model
    ):
        raise ValueError("Qwen provider requires qwen_base_url and qwen_model")
