from io import BytesIO

from fastapi.testclient import TestClient
from pypdf import PdfWriter

from services.api.app.main import app

HEADERS = {"X-API-Key": "test-key"}


def blank_pdf() -> bytes:
    output = BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.write(output)
    return output.getvalue()


def create_batch(client: TestClient) -> str:
    response = client.post("/v1/batches", json={"privacy_mode": "sanitized"}, headers=HEADERS)
    return response.json()["batch_id"]


def test_blank_pdf_is_accepted_but_requires_ocr() -> None:
    client = TestClient(app)
    batch_id = create_batch(client)
    response = client.post(
        f"/v1/batches/{batch_id}/documents",
        files={"file": ("scan.pdf", blank_pdf(), "application/pdf")},
        headers=HEADERS,
    )
    assert response.status_code == 201
    assert response.json()["state"] == "review_required"
    assert response.json()["review_reasons"] == ["ocr_required"]


def test_duplicate_pdf_is_detected() -> None:
    client = TestClient(app)
    batch_id = create_batch(client)
    pdf = blank_pdf()
    first = client.post(
        f"/v1/batches/{batch_id}/documents",
        files={"file": ("first.pdf", pdf, "application/pdf")},
        headers=HEADERS,
    )
    second = client.post(
        f"/v1/batches/{batch_id}/documents",
        files={"file": ("second.pdf", pdf, "application/pdf")},
        headers=HEADERS,
    )
    assert first.status_code == 201
    assert second.status_code == 201
    assert second.json()["state"] == "duplicate"
    assert second.json()["duplicate_of"] == first.json()["document_id"]


def test_non_pdf_is_rejected() -> None:
    client = TestClient(app)
    batch_id = create_batch(client)
    response = client.post(
        f"/v1/batches/{batch_id}/documents",
        files={"file": ("fake.pdf", b"not a pdf", "application/pdf")},
        headers=HEADERS,
    )
    assert response.status_code == 415
