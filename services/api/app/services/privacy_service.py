import re
from dataclasses import dataclass

from services.api.app.models.privacy import PrivacyMode


@dataclass(frozen=True)
class SanitizationResult:
    text: str
    redactions: int


class PrivacyService:
    """Deterministic local redaction layer.

    This exists so the local demo can honor the architectural rule that configured sensitive
    data is removed before generative extraction. AWS Comprehend will replace/augment this layer.
    """

    _account_pattern = (
        r"(?i)\b(?:account|acct)\s*(?:number|#|no\.)?\s*[:#-]?\s*\d{6,17}\b"
    )
    _patterns = (
        (re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b"), "[EMAIL]"),
        (
            re.compile(r"(?<!\d)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}(?!\d)"),
            "[PHONE]",
        ),
        (re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)"), "[SSN]"),
        (re.compile(_account_pattern), "[ACCOUNT]"),
    )
    _maximum_patterns = (
        (re.compile(r"(?im)^(resident|tenant)(?:\s+name)?\s*:\s*.+$"), r"\1: [RESIDENT]"),
        (re.compile(r"(?im)^address\s*:\s*.+$"), "Address: [ADDRESS]"),
    )

    def sanitize(self, text: str, mode: PrivacyMode) -> SanitizationResult:
        if mode is PrivacyMode.STANDARD:
            return SanitizationResult(text=text, redactions=0)

        output = text
        redactions = 0
        patterns = self._patterns + (
            self._maximum_patterns if mode is PrivacyMode.MAXIMUM else ()
        )
        for pattern, replacement in patterns:
            output, count = pattern.subn(replacement, output)
            redactions += count
        return SanitizationResult(text=output, redactions=redactions)
