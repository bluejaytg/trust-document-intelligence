import csv
from io import StringIO
from uuid import UUID

from services.api.app.models.accounts_payable import (
    APTransaction,
    ReconciliationEntry,
    ReconciliationStatus,
    ReconciliationSummary,
)
from services.api.app.models.document import DocumentType
from services.api.app.models.normalized_record import NormalizedRecord
from services.api.app.services.repository import repository


class ReconciliationService:
    """Compare statement lines with source transactions using deterministic rules."""

    amount_tolerance = 0.01

    def build(self, batch_id: UUID, tenant_id: str) -> ReconciliationSummary | None:
        if repository.get_batch(batch_id, tenant_id) is None:
            return None
        return self.build_from_records(
            batch_id,
            repository.list_records(batch_id, tenant_id),
        )

    def build_from_records(
        self,
        batch_id: UUID,
        records: list[NormalizedRecord],
    ) -> ReconciliationSummary:
        sources: list[tuple[NormalizedRecord, APTransaction]] = []
        statements: list[tuple[NormalizedRecord, APTransaction]] = []

        for record in records:
            if record.document_type in {DocumentType.INVOICE, DocumentType.RECEIPT}:
                sources.extend(
                    (record, transaction)
                    for transaction in record.accounts_payable.transactions
                )
            elif record.document_type is DocumentType.VENDOR_STATEMENT:
                statements.extend(
                    (record, transaction)
                    for transaction in record.accounts_payable.statement_entries
                )

        sources_by_number: dict[str, list[tuple[NormalizedRecord, APTransaction]]] = {}
        for record, transaction in sources:
            key = self._invoice_key(transaction.invoice_number)
            if key:
                sources_by_number.setdefault(key, []).append((record, transaction))

        entries: list[ReconciliationEntry] = []
        used_sources: set[tuple[UUID, int | None, str | None]] = set()

        for statement_record, statement in statements:
            key = self._invoice_key(statement.invoice_number)
            candidates = list(sources_by_number.get(key, [])) if key else []
            candidates = self._same_vendor_candidates(statement_record, candidates)
            property_reference = self._property_reference(statement_record, statement)

            if not candidates:
                entries.append(
                    self._entry(
                        statement_record=statement_record,
                        statement=statement,
                        status=ReconciliationStatus.MISSING_INVOICE,
                        property_reference=property_reference,
                    )
                )
                continue

            if len(candidates) > 1:
                for duplicate_record, duplicate_source in candidates:
                    used_sources.add(
                        self._source_identity(duplicate_record, duplicate_source)
                    )
                first_record, first_source = candidates[0]
                entries.append(
                    self._entry(
                        statement_record=statement_record,
                        statement=statement,
                        source_record=first_record,
                        source=first_source,
                        status=ReconciliationStatus.DUPLICATE_INVOICE,
                        property_reference=property_reference
                        or self._property_reference(first_record, first_source),
                    )
                )
                continue

            source_record, source = candidates[0]
            used_sources.add(self._source_identity(source_record, source))
            difference = self._difference(source.total, statement.total)
            status = (
                ReconciliationStatus.MATCHED
                if difference is not None and abs(difference) <= self.amount_tolerance
                else ReconciliationStatus.AMOUNT_MISMATCH
            )
            entries.append(
                self._entry(
                    statement_record=statement_record,
                    statement=statement,
                    source_record=source_record,
                    source=source,
                    status=status,
                    property_reference=property_reference
                    or self._property_reference(source_record, source),
                )
            )

        for source_record, source in sources:
            if self._source_identity(source_record, source) in used_sources:
                continue
            property_reference = self._property_reference(source_record, source)
            entries.append(
                ReconciliationEntry(
                    invoice_number=source.invoice_number,
                    vendor_name=source_record.vendor.name,
                    transaction_date=source.transaction_date,
                    property_reference=property_reference,
                    buyer=source.buyer,
                    source_file=source_record.source.filename,
                    invoice_amount=source.total,
                    status=ReconciliationStatus.UNLISTED_INVOICE,
                    needs_property_mapping=property_reference is None,
                )
            )

        summary = ReconciliationSummary(
            batch_id=batch_id,
            statement_transactions=len(statements),
            invoice_transactions=len(sources),
            statement_total=self._transaction_total(statements),
            invoice_total=self._transaction_total(sources),
            entries=entries,
        )
        self._count(summary)
        summary.balanced = (
            summary.statement_transactions > 0
            and summary.missing_invoices == 0
            and summary.amount_mismatches == 0
            and summary.unlisted_invoices == 0
            and summary.duplicate_invoices == 0
            and summary.needs_property_mapping == 0
        )
        return summary

    def to_csv(self, summary: ReconciliationSummary) -> bytes:
        """Return a neutral CSV that can be mapped to downstream systems later."""

        output = StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(
            [
                "Status",
                "Vendor",
                "Invoice Number",
                "Transaction Date",
                "Property / Job",
                "Buyer",
                "Statement Amount",
                "Invoice Amount",
                "Difference",
                "Source File",
                "Needs Property Mapping",
            ]
        )
        for entry in summary.entries:
            writer.writerow(
                [
                    entry.status.value,
                    entry.vendor_name,
                    entry.invoice_number,
                    entry.transaction_date,
                    entry.property_reference,
                    entry.buyer,
                    entry.statement_amount,
                    entry.invoice_amount,
                    entry.difference,
                    entry.source_file,
                    entry.needs_property_mapping,
                ]
            )
        return output.getvalue().encode("utf-8-sig")

    def _same_vendor_candidates(
        self,
        statement_record: NormalizedRecord,
        candidates: list[tuple[NormalizedRecord, APTransaction]],
    ) -> list[tuple[NormalizedRecord, APTransaction]]:
        statement_vendor = self._vendor_key(statement_record.vendor.name)
        if statement_vendor is None:
            return candidates
        return [
            candidate
            for candidate in candidates
            if self._vendor_key(candidate[0].vendor.name) == statement_vendor
        ]

    def _entry(
        self,
        *,
        statement_record: NormalizedRecord,
        statement: APTransaction,
        status: ReconciliationStatus,
        property_reference: str | None,
        source_record: NormalizedRecord | None = None,
        source: APTransaction | None = None,
    ) -> ReconciliationEntry:
        return ReconciliationEntry(
            invoice_number=statement.invoice_number,
            vendor_name=(source_record.vendor.name if source_record else None)
            or statement_record.vendor.name,
            transaction_date=statement.transaction_date
            or (source.transaction_date if source else None),
            property_reference=property_reference,
            buyer=source.buyer if source else None,
            source_file=source_record.source.filename if source_record else None,
            statement_amount=statement.total,
            invoice_amount=source.total if source else None,
            difference=self._difference(source.total, statement.total) if source else None,
            status=status,
            needs_property_mapping=property_reference is None,
        )

    @staticmethod
    def _invoice_key(value: str | None) -> str | None:
        if value is None:
            return None
        key = "".join(character for character in value.upper() if character.isalnum())
        return key or None

    @staticmethod
    def _vendor_key(value: str | None) -> str | None:
        if value is None:
            return None
        key = "".join(character for character in value.upper() if character.isalnum())
        return key or None

    @staticmethod
    def _source_identity(
        record: NormalizedRecord,
        transaction: APTransaction,
    ) -> tuple[UUID, int | None, str | None]:
        return record.document_id, transaction.source_page, transaction.invoice_number

    @staticmethod
    def _property_reference(
        record: NormalizedRecord,
        transaction: APTransaction,
    ) -> str | None:
        value = transaction.job_reference or record.property.name
        if value is None or value.strip() in {"", ".", "-"}:
            return None
        return value.strip()

    @staticmethod
    def _difference(
        invoice_amount: float | None,
        statement_amount: float | None,
    ) -> float | None:
        if invoice_amount is None or statement_amount is None:
            return None
        return round(invoice_amount - statement_amount, 2)

    @staticmethod
    def _transaction_total(
        transactions: list[tuple[NormalizedRecord, APTransaction]],
    ) -> float:
        return round(sum(transaction.total or 0 for _, transaction in transactions), 2)

    @staticmethod
    def _count(summary: ReconciliationSummary) -> None:
        for entry in summary.entries:
            if entry.status is ReconciliationStatus.MATCHED:
                summary.matched += 1
            elif entry.status is ReconciliationStatus.MISSING_INVOICE:
                summary.missing_invoices += 1
            elif entry.status is ReconciliationStatus.AMOUNT_MISMATCH:
                summary.amount_mismatches += 1
            elif entry.status is ReconciliationStatus.UNLISTED_INVOICE:
                summary.unlisted_invoices += 1
            elif entry.status is ReconciliationStatus.DUPLICATE_INVOICE:
                summary.duplicate_invoices += 1
            if entry.needs_property_mapping:
                summary.needs_property_mapping += 1


reconciliation_service = ReconciliationService()
