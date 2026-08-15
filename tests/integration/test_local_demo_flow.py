import csv
from io import BytesIO, StringIO

from fastapi.testclient import TestClient
from openpyxl import load_workbook

from services.api.app.main import app

HEADERS = {"X-API-Key": "test-key"}


def synthetic_pdf(lines: list[str]) -> bytes:
    """Build a tiny text PDF without adding a test-only PDF generation dependency."""

    def escape_pdf_text(value: str) -> str:
        return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    commands = ["BT", "/F1 12 Tf", "72 720 Td", "14 TL"]
    for index, line in enumerate(lines):
        if index:
            commands.append("T*")
        commands.append(f"({escape_pdf_text(line)}) Tj")
    commands.append("ET")
    stream = "\n".join(commands).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
    ]

    output = BytesIO()
    output.write(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(output.tell())
        output.write(f"{number} 0 obj\n".encode())
        output.write(obj)
        output.write(b"\nendobj\n")

    xref_offset = output.tell()
    output.write(f"xref\n0 {len(objects) + 1}\n".encode())
    output.write(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.write(f"{offset:010d} 00000 n \n".encode())
    output.write(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode()
    )
    return output.getvalue()


def test_local_pdf_to_review_to_export_flow() -> None:
    client = TestClient(app)
    batch_response = client.post(
        "/v1/batches",
        json={"privacy_mode": "sanitized"},
        headers=HEADERS,
    )
    assert batch_response.status_code == 201
    batch_id = batch_response.json()["batch_id"]

    pdf = synthetic_pdf(
        [
            "INVOICE",
            "Unit: 204",
            "Vendor: Example Plumbing",
            "Invoice # INV-DEMO-001",
            "Work Order # WO-DEMO-001",
            "Repair completed for leaking sink fixture in the kitchen.",
            "Total: $425.50",
        ]
    )
    upload_response = client.post(
        f"/v1/batches/{batch_id}/documents",
        files={"file": ("synthetic-invoice.pdf", pdf, "application/pdf")},
        headers=HEADERS,
    )
    assert upload_response.status_code == 201
    document = upload_response.json()
    assert document["state"] == "review_required"
    assert document["document_type"] == "invoice"
    assert document["review_reasons"] == ["property"]

    records_response = client.get(f"/v1/batches/{batch_id}/records", headers=HEADERS)
    assert records_response.status_code == 200
    records = records_response.json()
    assert len(records) == 1
    record = records[0]
    assert record["vendor"]["name"] == "Example Plumbing"
    assert record["unit"]["unit_number"] == "204"
    assert record["financial"]["invoice_amount"] == 425.5
    assert record["external_references"] == {
        "invoice_number": "INV-DEMO-001",
        "work_order_number": "WO-DEMO-001",
    }

    review_response = client.patch(
        f"/v1/records/{document['document_id']}",
        json={"property_name": "Demo Harbor Apartments", "mark_reviewed": True},
        headers=HEADERS,
    )
    assert review_response.status_code == 200
    reviewed = review_response.json()
    assert reviewed["property"]["name"] == "Demo Harbor Apartments"
    assert reviewed["review"] == {
        "required": False,
        "reasons": [],
        "human_reviewed": True,
    }

    batch_after_review = client.get(f"/v1/batches/{batch_id}", headers=HEADERS)
    assert batch_after_review.status_code == 200
    assert batch_after_review.json()["state"] == "completed"
    assert batch_after_review.json()["records_requiring_review"] == 0

    summary_response = client.get(f"/v1/batches/{batch_id}/summary", headers=HEADERS)
    assert summary_response.status_code == 200
    summary = summary_response.json()
    assert summary["documents_processed"] == 1
    assert summary["records_requiring_review"] == 0
    assert summary["total_invoice_amount"] == 425.5

    csv_response = client.get(
        f"/v1/batches/{batch_id}/export?format=csv",
        headers=HEADERS,
    )
    assert csv_response.status_code == 200
    csv_rows = list(csv.reader(StringIO(csv_response.content.decode("utf-8-sig"))))
    headers = csv_rows[0]
    row = dict(zip(headers, csv_rows[1], strict=True))
    assert row["Invoice Number"] == "INV-DEMO-001"
    assert row["Property"] == "Demo Harbor Apartments"
    assert row["Invoice Amount"] == "425.5"
    assert row["Review Required"] == "False"

    xlsx_response = client.get(
        f"/v1/batches/{batch_id}/export?format=xlsx",
        headers=HEADERS,
    )
    assert xlsx_response.status_code == 200
    workbook = load_workbook(BytesIO(xlsx_response.content), read_only=True)
    sheet = workbook["Document Intelligence"]
    xlsx_headers = [
        sheet.cell(row=1, column=column).value
        for column in range(1, sheet.max_column + 1)
    ]
    xlsx_row = {
        header: sheet.cell(row=2, column=column).value
        for column, header in enumerate(xlsx_headers, start=1)
    }
    assert xlsx_row["Invoice Number"] == "INV-DEMO-001"
    assert xlsx_row["Property"] == "Demo Harbor Apartments"
    assert xlsx_row["Invoice Amount"] == 425.5
    assert xlsx_row["Review Required"] is False

    audit_response = client.get(f"/v1/batches/{batch_id}/audit", headers=HEADERS)
    assert audit_response.status_code == 200
    event_types = [event["event_type"] for event in audit_response.json()]
    assert "document_processed" in event_types
    assert "record_human_updated" in event_types
