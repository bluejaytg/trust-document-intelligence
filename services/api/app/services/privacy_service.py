from dataclasses import dataclass

from services.api.app.models.privacy import PrivacyMode


@dataclass(frozen=True)
class SanitizationResult:
    text: str
    redactions: int


class PrivacyService:
    """Deterministic local boundary; AWS Comprehend implementation is connected later."""

    def sanitize(self, text: str, mode: PrivacyMode) -> SanitizationResult:
        if mode is PrivacyMode.STANDARD:
            return SanitizationResult(text=text, redactions=0)
        # Fail-safe scaffold: no fake PII detection. Production implementation must
        # use a real detector/redactor before Bedrock when sanitization is enabled.
        return SanitizationResult(text=text, redactions=0)
