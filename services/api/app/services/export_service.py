from io import BytesIO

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
    "Review Required",
]


class ExportService:
    def to_xlsx(self, records: list[NormalizedRecord]) -> bytes:
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Document Intelligence"
        sheet.append(EXPORT_HEADERS)
        for record in records:
            sheet.append(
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
                    record.review.required,
                ]
            )
        output = BytesIO()
        workbook.save(output)
        return output.getvalue()
