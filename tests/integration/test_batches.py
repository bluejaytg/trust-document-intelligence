from fastapi.testclient import TestClient

from services.api.app.main import app


def test_create_and_get_batch() -> None:
    client = TestClient(app)
    created = client.post("/v1/batches", json={"privacy_mode": "sanitized"})
    assert created.status_code == 201
    batch_id = created.json()["batch_id"]

    fetched = client.get(f"/v1/batches/{batch_id}")
    assert fetched.status_code == 200
    assert fetched.json()["privacy_mode"] == "sanitized"
