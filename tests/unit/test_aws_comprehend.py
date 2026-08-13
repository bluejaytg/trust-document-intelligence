from services.api.app.integrations.aws.comprehend import AwsComprehendSanitizer
from services.api.app.models.privacy import PrivacyMode


class FakeComprehend:
    def detect_pii_entities(self, *, Text, LanguageCode):
        start = Text.index("jane@example.com")
        return {
            "Entities": [
                {
                    "BeginOffset": start,
                    "EndOffset": start + len("jane@example.com"),
                    "Score": 0.99,
                    "Type": "EMAIL",
                }
            ]
        }


def test_sanitized_mode_redacts_before_bedrock() -> None:
    service = AwsComprehendSanitizer(FakeComprehend())
    result = service.sanitize("Email jane@example.com Unit 204", PrivacyMode.SANITIZED)
    assert result.text == "Email [EMAIL] Unit 204"
    assert result.redactions == 1


def test_standard_mode_does_not_call_redactor() -> None:
    service = AwsComprehendSanitizer(FakeComprehend())
    result = service.sanitize("Email jane@example.com", PrivacyMode.STANDARD)
    assert result.text == "Email jane@example.com"


def test_chunking_preserves_tokens_at_request_boundaries() -> None:
    text = "alpha beta jane@example.com gamma delta"
    chunks = AwsComprehendSanitizer._chunks(text, max_bytes=22)
    assert "".join(chunks) == text
    assert any("jane@example.com" in chunk for chunk in chunks)
