import re

from services.api.app.models.accounts_payable import APDocumentData, APTransaction
from services.api.app.models.document import DocumentType
from services.api.app.models.normalized_record import NormalizedRecord


class AccountsPayableExtractionService:
    """Extract vendor transaction details from text available to the local demo pipeline."""

    _date = r"\d{1,2}/\d{1,2}/\d{2,4}"
    _money = r"[0-9][0-9,]*\.\d{2}"
    _statement_row = re.compile(
        rf"(?im)^\s*({_date})\s+\S+\s+Invoice\s+([A-Za-z0-9-]+)\s+"
        rf"(.+?)\s+({_money})\s+({_money})\s*$"
    )
    _statement_row_alt = re.compile(
        rf"(?im)^\s*([A-Za-z0-9-]+)\s+({_date})\s+(.+?)\s+"
        rf"({_money})\s+({_money})\s+([A-Za-z0-9-]+)\s+({_money})(?:\s+.*)?$"
    )
    _reference_labels = {
        "job",
        "property",
        "property job",
        "job property",
        "job number",
        "property number",
        "job reference",
        "property reference",
        "account job",
    }
    _non_reference_prefixes = (
        "invoice",
        "date",
        "vendor",
        "account",
        "description",
        "subtotal",
        "sales tax",
        "tax",
        "total",
        "amount due",
        "buyer",
        "unit",
    )

    def enrich(self, record: NormalizedRecord, page_texts: list[str]) -> NormalizedRecord:
        if record.document_type not in {
            DocumentType.INVOICE,
            DocumentType.RECEIPT,
            DocumentType.VENDOR_STATEMENT,
        }:
            return record

        if record.property.name and not self._meaningful_reference(record.property.name):
            record.property.name = None

        full_text = "\n".join(page_texts)
        vendor_name = self._vendor_name(full_text)
        if vendor_name and not record.vendor.name:
            record.vendor.name = vendor_name

        if record.document_type is DocumentType.VENDOR_STATEMENT:
            record.accounts_payable = self._statement_data(full_text)
            self._remove_low_confidence(record, "property")
            if not record.accounts_payable.statement_entries:
                self._add_review_reason(record, "statement_entries")
            return record

        transactions = [
            transaction
            for page_number, text in enumerate(page_texts, start=1)
            if text.strip()
            if (transaction := self._invoice_transaction(text, page_number)) is not None
        ]
        record.accounts_payable = APDocumentData(transactions=transactions)

        if not transactions:
            self._add_review_reason(record, "ap_transactions")
            return record

        totals = [item.total for item in transactions if item.total is not None]
        if totals:
            record.financial.invoice_amount = round(sum(totals), 2)
            self._remove_low_confidence(record, "financial_amount")

        job_refs = [item.job_reference for item in transactions]
        if all(self._meaningful_reference(value) for value in job_refs):
            self._remove_low_confidence(record, "property")
            if len(transactions) == 1 and not self._meaningful_reference(record.property.name):
                record.property.name = transactions[0].job_reference
        elif (
            not self._meaningful_reference(record.property.name)
            and "property" not in record.review.reasons
        ):
            self._add_review_reason(record, "ap_property_mapping")

        if record.document_type is DocumentType.INVOICE and any(
            not item.invoice_number for item in transactions
        ):
            self._add_review_reason(record, "invoice_number")
        if any(item.total is None for item in transactions):
            self._add_review_reason(record, "financial_amount")

        if len(transactions) == 1 and transactions[0].invoice_number:
            record.external_references.setdefault(
                "invoice_number", transactions[0].invoice_number
            )
        return record

    def _statement_data(self, text: str) -> APDocumentData:
        entries: list[APTransaction] = []
        seen: set[str] = set()

        for match in self._statement_row.finditer(text):
            invoice_number = match.group(2).strip()
            if invoice_number in seen:
                continue
            seen.add(invoice_number)
            entries.append(
                APTransaction(
                    invoice_number=invoice_number,
                    transaction_date=match.group(1),
                    job_reference=self._clean_reference(match.group(3)),
                    total=self._amount(match.group(4)),
                )
            )

        for match in self._statement_row_alt.finditer(text):
            invoice_number = match.group(1).strip()
            repeated_number = match.group(6).strip()
            if invoice_number != repeated_number or invoice_number in seen:
                continue
            seen.add(invoice_number)
            entries.append(
                APTransaction(
                    invoice_number=invoice_number,
                    transaction_date=match.group(2),
                    job_reference=self._clean_reference(match.group(3)),
                    total=self._amount(match.group(7)),
                )
            )

        statement_balance = self._first_amount(
            text,
            (
                rf"(?im)^\s*Balance Due\s*:?\s*\$?({self._money})\s*$",
                rf"(?im)^\s*Ending Balance\s*:?\s*\$?({self._money})\s*$",
            ),
        )
        if statement_balance is None and entries:
            statement_balance = round(sum(item.total or 0 for item in entries), 2)

        return APDocumentData(
            statement_entries=entries,
            statement_date=self._first_value(
                text,
                (
                    rf"(?i)Statement Date\s*:?\s*({self._date})",
                    rf"(?im)^\s*Date\s+({self._date})\s*$",
                ),
            ),
            statement_due_date=self._first_value(
                text,
                (
                    rf"(?i)Pay By\s+({self._date})",
                    rf"(?i)due\s+({self._date})",
                ),
            ),
            statement_balance=statement_balance,
            account_number=self._first_value(
                text,
                (
                    r"(?i)Customer\s*#\s*:?\s*([A-Za-z0-9-]+)",
                    r"(?i)Acct\s*:?\s*([A-Za-z0-9-]+)",
                ),
            ),
        )

    def _invoice_transaction(self, text: str, page_number: int) -> APTransaction | None:
        total = self._first_amount(
            text,
            (
                rf"(?i)Invoice Total of\s*\$?({self._money})",
                rf"(?im)^\s*(?:Grand )?Total\s*:?\s*\$?({self._money})\s*$",
                rf"(?i)Amount Due\s*:?\s*\$?({self._money})",
            ),
        )
        invoice_number = self._invoice_number(text)
        job_reference = self._job_reference(text)

        if total is None and invoice_number is None and job_reference is None:
            return None

        return APTransaction(
            invoice_number=invoice_number,
            transaction_date=self._first_value(
                text,
                (
                    rf"(?i)SOLD ON\s+({self._date})",
                    rf"(?i)Invoice Date\s*:?\s*({self._date})",
                    rf"(?i)Date\s*:?\s*({self._date})",
                ),
            ),
            due_date=self._first_value(
                text,
                (
                    rf"(?i)due\s+({self._date})",
                    rf"(?i)Pay By\s+({self._date})",
                ),
            ),
            job_reference=job_reference,
            buyer=self._first_value(text, (r"(?im)^\s*Buyer\s*:\s*(.+?)\s*$",)),
            subtotal=self._first_amount(
                text,
                (rf"(?im)^\s*SubTotal\s*:?\s*\$?({self._money})\s*$",),
            ),
            sales_tax=self._first_amount(
                text,
                (rf"(?im)^\s*Sales Tax\s*:?\s*\$?({self._money})\s*$",),
            ),
            total=total,
            source_page=page_number,
        )

    def _invoice_number(self, text: str) -> str | None:
        value = self._first_value(
            text,
            (
                r"(?im)^\s*Invoice\s*(?:#|No\.?|Number)?\s*[:#-]?\s*"
                r"([A-Za-z0-9-]{4,})\s*$",
                r"(?i)Invoice\s*(?:#|No\.?|Number)\s*[:#-]?\s*([A-Za-z0-9-]{4,})",
                r"\b(\d{4}-\d{5,})\b",
            ),
        )
        return value.upper() if value else None

    def _job_reference(self, text: str) -> str | None:
        value = self._first_value(
            text,
            (
                r"(?im)^\s*CUSTOMER PO#\s*:?\s*(.+?)\s*$",
                r"(?im)^\s*(?:Property\s*/\s*Job|Job\s*/\s*Property)\s*:\s*(.+?)\s*$",
                r"(?im)^\s*(?:Job|Property)(?: Number| Reference)?\s*:\s*(.+?)\s*$",
                r"(?im)^\s*(?:Job|Property)\s*#\s*(.+?)\s*$",
                r"(?ims)ACCOUNT\s+JOB\s+Item\s+([A-Za-z0-9][A-Za-z0-9 .#'-]{1,40})",
            ),
        )
        cleaned = self._clean_reference(value)
        if cleaned:
            return cleaned

        lines = [line.strip() for line in text.splitlines()]
        for index, line in enumerate(lines[:-1]):
            if self._normalize_reference_label(line) not in self._reference_labels:
                continue
            for candidate in lines[index + 1 :]:
                if not candidate:
                    continue
                cleaned = self._clean_reference(candidate)
                if cleaned and not self._looks_like_non_reference_field(candidate):
                    return cleaned
                break
        return None

    @staticmethod
    def _vendor_name(text: str) -> str | None:
        explicit = re.search(r"(?im)^\s*Vendor(?: Name)?\s*:\s*(.+?)\s*$", text)
        if explicit:
            return explicit.group(1).strip()[:120]

        lines = [line.strip() for line in text.splitlines() if line.strip()]
        for index, line in enumerate(lines):
            lower = line.lower()
            if "d/b/a" in lower:
                trailing = re.split(r"(?i)d/b/a", line, maxsplit=1)[-1].strip()
                if trailing:
                    return trailing[:120]
                if index + 1 < len(lines):
                    return lines[index + 1][:120]

        business_terms = (" supply", " hardware", " lumber", " paint", " inc", " llc")
        for line in lines[:15]:
            lower = f" {line.lower()}"
            if any(term in lower for term in business_terms) and "sold to" not in lower:
                return line[:120]
        return None

    @staticmethod
    def _first_value(text: str, patterns: tuple[str, ...]) -> str | None:
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                value = match.group(1).strip()
                if value:
                    return value
        return None

    def _first_amount(self, text: str, patterns: tuple[str, ...]) -> float | None:
        value = self._first_value(text, patterns)
        return self._amount(value) if value else None

    @staticmethod
    def _amount(value: str) -> float:
        return float(value.replace(",", ""))

    @classmethod
    def _clean_reference(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = " ".join(value.split()).strip(" :-")
        normalized = cls._normalize_reference_label(cleaned)
        if normalized in {"", "n a", "na", "none", "unknown"}:
            return None
        if normalized in cls._reference_labels:
            return None
        return cleaned[:80]

    @classmethod
    def _meaningful_reference(cls, value: str | None) -> bool:
        return cls._clean_reference(value) is not None

    @staticmethod
    def _normalize_reference_label(value: str) -> str:
        return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()

    @classmethod
    def _looks_like_non_reference_field(cls, value: str) -> bool:
        normalized = cls._normalize_reference_label(value)
        return any(
            normalized == prefix or normalized.startswith(f"{prefix} ")
            for prefix in cls._non_reference_prefixes
        )

    @staticmethod
    def _remove_low_confidence(record: NormalizedRecord, reason: str) -> None:
        record.confidence.low_confidence_fields = [
            item for item in record.confidence.low_confidence_fields if item != reason
        ]
        record.review.reasons = [item for item in record.review.reasons if item != reason]
        record.review.required = bool(record.review.reasons)

    @staticmethod
    def _add_review_reason(record: NormalizedRecord, reason: str) -> None:
        if reason not in record.confidence.low_confidence_fields:
            record.confidence.low_confidence_fields.append(reason)
        if reason not in record.review.reasons:
            record.review.reasons.append(reason)
        record.review.required = True
