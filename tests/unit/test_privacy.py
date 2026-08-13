from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.privacy_service import PrivacyService


def test_standard_privacy_mode_preserves_text() -> None:
    result = PrivacyService().sanitize("Unit 204", PrivacyMode.STANDARD)
    assert result.text == "Unit 204"
    assert result.redactions == 0


def test_sanitized_mode_redacts_common_sensitive_identifiers() -> None:
    text = "Resident email jane@example.com phone 843-555-1212 SSN 123-45-6789"
    result = PrivacyService().sanitize(text, PrivacyMode.SANITIZED)
    assert "jane@example.com" not in result.text
    assert "843-555-1212" not in result.text
    assert "123-45-6789" not in result.text
    assert result.redactions == 3


def test_maximum_mode_aliases_labeled_resident_and_address() -> None:
    text = "Resident: Jane Doe\nAddress: 123 Main Street\nUnit: 204"
    result = PrivacyService().sanitize(text, PrivacyMode.MAXIMUM)
    assert "Jane Doe" not in result.text
    assert "123 Main Street" not in result.text
    assert "Unit: 204" in result.text
