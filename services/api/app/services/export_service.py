import csv
from io import BytesIO, StringIO

from openpyxl import Workbook

from services.api.app.models.normalized_record import NormalizedRecord

EXPORT_HEADERS = [
    "Source File",
    "Document Type",
    "Property",
    "Unit",
    "Vendor",
    "Category",
    "Risk Category",
    "Description",
    "Estimated Cost",
    "Invoice Amount",
    "Privacy Mode",
    "Confidence",
    "Review Required",
    "Source Pages",
]


class ExportService:
    def rows(self, records: list[NormalizedRecord]) -> list[list[object]]:
        return [
            [
                record.source.filename,
                record.document_type.value,
                record.property.name,
                record.unit.unit_number,
                record.vendor.name,
                record.maintenance_category.value if record.maintenance_category else None,
                record.risk.category.value if record.risk.category else None,
                record.description,
                record.financial.estimated_cost,
                record.financial.invoice_amount,
                record.privacy_mode.value,
                record.confidence.overall,
                record.review.required,
                ",".join(str(page) for page in record.source_pages),
            ]
            for record in records
        ]

    def to_xlsx(self, records: list[NormalizedRecord]) -> bytes:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Document Intelligence"
        sheet.append(EXPORT_HEADERS)
        for row in self.rows(records):
            sheet.append(row)
        output = BytesIO()
        workbook.save(output)
        return output.getvalue()

    def to_csv(self, records: list[NormalizedRecord]) -> bytes:
        output = StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(EXPORT_HEADERS)
        writer.writerows(self.rows(records))
        return output.getvalue().encode("utf-8-sig")


export_service = ExportService()
