from fastapi.testclient import TestClient

from services.api.app.main import app

HEADERS = {"X-API-Key": "test-key"}


def test_create_and_get_batch() -> None:
    client = TestClient(app)
    created = client.post("/v1/batches", json={"privacy_mode": "sanitized"}, headers=HEADERS)
    assert created.status_code == 201
    batch_id = created.json()["batch_id"]
    assert "tenant_id" not in created.json()

    fetched = client.get(f"/v1/batches/{batch_id}", headers=HEADERS)
    assert fetched.status_code == 200
    assert fetched.json()["privacy_mode"] == "sanitized"


def test_batch_requires_authentication() -> None:
    response = TestClient(app).post("/v1/batches", json={"privacy_mode": "sanitized"})
    assert response.status_code == 401
