import re
from dataclasses import dataclass

from services.api.app.models.privacy import PrivacyMode

_SANITIZED_TYPES = {
    "BANK_ACCOUNT_NUMBER",
    "BANK_ROUTING",
    "CREDIT_DEBIT_CVV",
    "CREDIT_DEBIT_EXPIRY",
    "CREDIT_DEBIT_NUMBER",
    "EMAIL",
    "PASSWORD",
    "PHONE",
    "PIN",
    "SSN",
}


@dataclass(frozen=True)
class PiiSanitizationResult:
    text: str
    redactions: int


class AwsComprehendSanitizer:
    def __init__(self, client, *, score_threshold: float = 0.80) -> None:
        self.client = client
        self.score_threshold = score_threshold

    def sanitize(self, text: str, mode: PrivacyMode) -> PiiSanitizationResult:
        if mode is PrivacyMode.STANDARD or not text:
            return PiiSanitizationResult(text=text, redactions=0)

        output: list[str] = []
        total = 0
        for chunk in self._chunks(text):
            response = self.client.detect_pii_entities(Text=chunk, LanguageCode="en")
            entities = [
                entity
                for entity in response.get("Entities", [])
                if float(entity.get("Score", 0)) >= self.score_threshold
                and self._should_redact(str(entity.get("Type", "")), mode)
            ]
            redacted = chunk
            for entity in sorted(entities, key=lambda item: int(item["BeginOffset"]), reverse=True):
                start = int(entity["BeginOffset"])
                end = int(entity["EndOffset"])
                entity_type = str(entity["Type"])
                redacted = f"{redacted[:start]}[{entity_type}]{redacted[end:]}"
                total += 1
            output.append(redacted)
        return PiiSanitizationResult(text="".join(output), redactions=total)

    @staticmethod
    def _should_redact(entity_type: str, mode: PrivacyMode) -> bool:
        if mode is PrivacyMode.MAXIMUM:
            return True
        return entity_type in _SANITIZED_TYPES

    @staticmethod
    def _chunks(text: str, max_bytes: int = 90_000) -> list[str]:
        if len(text.encode("utf-8")) <= max_bytes:
            return [text]

        tokens = re.findall(r"\S+\s*|\s+", text)
        chunks: list[str] = []
        current: list[str] = []
        current_bytes = 0
        for token in tokens:
            token_bytes = len(token.encode("utf-8"))
            if token_bytes > max_bytes:
                raise ValueError("Single text token exceeds Comprehend request limit")
            if current and current_bytes + token_bytes > max_bytes:
                chunks.append("".join(current))
                current = []
                current_bytes = 0
            current.append(token)
            current_bytes += token_bytes
        if current:
            chunks.append("".join(current))
        return chunks
