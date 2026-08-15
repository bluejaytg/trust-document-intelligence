import csv
from io import BytesIO, StringIO

from openpyxl import Workbook

from services.api.app.models.accounts_payable import APTransaction
from services.api.app.models.document import DocumentType
from services.api.app.models.normalized_record import NormalizedRecord

EXPORT_HEADERS = [
    "Source File",
    "Document Type",
    "Invoice Number",
    "Transaction Date",
    "Property",
    "Unit",
    "Vendor",
    "Buyer",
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
        rows: list[list[object]] = []
        for record in records:
            transactions = record.accounts_payable.transactions
            is_ap_source = record.document_type in {
                DocumentType.INVOICE,
                DocumentType.RECEIPT,
            }
            if is_ap_source and transactions:
                rows.extend(
                    self._transaction_row(record, transaction)
                    for transaction in transactions
                )
            else:
                rows.append(self._record_row(record))
        return rows

    def _transaction_row(
        self,
        record: NormalizedRecord,
        transaction: APTransaction,
    ) -> list[object]:
        source_pages = (
            [transaction.source_page]
            if transaction.source_page is not None
            else record.source_pages
        )
        return self._row(
            record,
            invoice_number=transaction.invoice_number,
            transaction_date=transaction.transaction_date,
            property_name=transaction.job_reference or record.property.name,
            buyer=transaction.buyer,
            invoice_amount=transaction.total,
            source_pages=source_pages,
        )

    def _record_row(self, record: NormalizedRecord) -> list[object]:
        return self._row(
            record,
            invoice_number=record.external_references.get("invoice_number"),
            transaction_date=None,
            property_name=record.property.name,
            buyer=None,
            invoice_amount=record.financial.invoice_amount,
            source_pages=record.source_pages,
        )

    @staticmethod
    def _row(
        record: NormalizedRecord,
        *,
        invoice_number: str | None,
        transaction_date: str | None,
        property_name: str | None,
        buyer: str | None,
        invoice_amount: float | None,
        source_pages: list[int],
    ) -> list[object]:
        return [
            record.source.filename,
            record.document_type.value,
            invoice_number,
            transaction_date,
            property_name,
            record.unit.unit_number,
            record.vendor.name,
            buyer,
            record.maintenance_category.value if record.maintenance_category else None,
            record.risk.category.value if record.risk.category else None,
            record.description,
            record.financial.estimated_cost,
            invoice_amount,
            record.privacy_mode.value,
            record.confidence.overall,
            record.review.required,
            ",".join(str(page) for page in source_pages),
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
