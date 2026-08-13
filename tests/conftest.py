import pytest

from services.api.app.config import settings
from services.api.app.services.repository import repository


@pytest.fixture(autouse=True)
def reset_state() -> None:
    repository.reset()
    settings.auth_required = True
    settings.demo_api_key = "test-key"
    settings.demo_tenant_id = "tenant-a"
