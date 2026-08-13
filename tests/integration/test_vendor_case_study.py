from io import BytesIO

from fastapi.testclient import TestClient

from services.api.app.main import app

HEADERS = {"X-API-Key": "test-key"}
AMOUNTS = [10.96, 32.91, 33.99, 58.30, 101.18, 69.65, 25.86, 146.48, 55.97, 103.71]
JOBS = [
    "PROPERTY A",
    "PROPERTY B",
    "PROPERTY C",
    "PROPERTY D",
    "PROPERTY D",
    "PROPERTY E",
    "PROPERTY E",
    "PROPERTY F",
    "PROPERTY G",
    "PROPERTY H",
]


def synthetic_pdf(lines: list[str]) -> bytes:
    """Build a small text PDF without adding a test-only dependency."""

    def escape(value: str) -> str:
        return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    commands = ["BT", "/F1 10 Tf", "54 740 Td", "12 TL"]
    for index, line in enumerate(lines):
        if index:
            commands.append("T*")
        commands.append(f"({escape(line)}) Tj")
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


def test_month_of_vendor_documents_reconciles_and_exports_csv() -> None:
    client = TestClient(app)
    batch_response = client.post(
        "/v1/batches",
        json={"privacy_mode": "sanitized"},
        headers=HEADERS,
    )
    assert batch_response.status_code == 201
    batch_id = batch_response.json()["batch_id"]

    for index, (job, amount) in enumerate(zip(JOBS, AMOUNTS, strict=True), start=1):
        invoice = synthetic_pdf(
            [
                "Example Builders Supply",
                "INVOICE",
                f"Invoice # DEMO-{index:03d}",
                f"SOLD ON 6/{index}/2026",
                f"CUSTOMER PO#: {job}",
                f"Invoice Total of {amount:.2f} due 07/10/2026.",
            ]
        )
        response = client.post(
            f"/v1/batches/{batch_id}/documents",
            files={"file": (f"invoice-{index:03d}.pdf", invoice, "application/pdf")},
            headers=HEADERS,
        )
        assert response.status_code == 201

    statement_lines = ["Example Builders Supply", "STATEMENT"]
    statement_lines.extend(
        f"06/{index:02d}/26 0 Invoice DEMO-{index:03d} {job} {amount:.2f} {amount:.2f}"
        for index, (job, amount) in enumerate(zip(JOBS, AMOUNTS, strict=True), start=1)
    )
    statement = synthetic_pdf(statement_lines)
    statement_response = client.post(
        f"/v1/batches/{batch_id}/documents",
        files={"file": ("statement.pdf", statement, "application/pdf")},
        headers=HEADERS,
    )
    assert statement_response.status_code == 201
    assert statement_response.json()["document_type"] == "vendor_statement"

    response = client.get(f"/v1/batches/{batch_id}/reconciliation", headers=HEADERS)
    assert response.status_code == 200
    summary = response.json()
    assert summary["statement_transactions"] == 10
    assert summary["invoice_transactions"] == 10
    assert summary["matched"] == 10
    assert summary["statement_total"] == 639.01
    assert summary["invoice_total"] == 639.01
    assert summary["balanced"] is True

    csv_response = client.get(
        f"/v1/batches/{batch_id}/reconciliation/export",
        headers=HEADERS,
    )
    assert csv_response.status_code == 200
    assert csv_response.headers["content-type"].startswith("text/csv")
    assert b"DEMO-001" in csv_response.content
    assert b"PROPERTY A" in csv_response.content
