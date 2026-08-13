from services.api.app.models.privacy import PrivacyMode
from services.api.app.services.privacy_service import PrivacyService


def test_standard_privacy_mode_preserves_text() -> None:
    result = PrivacyService().sanitize("Unit 204", PrivacyMode.STANDARD)
    assert result.text == "Unit 204"
    assert result.redactions == 0
