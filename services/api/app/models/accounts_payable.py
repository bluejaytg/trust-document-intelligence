from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field


class APTransaction(BaseModel):
    invoice_number: str | None = None
    transaction_date: str | None = None
    due_date: str | None = None
    job_reference: str | None = None
    buyer: str | None = None
    subtotal: float | None = Field(default=None, ge=0)
    sales_tax: float | None = Field(default=None, ge=0)
    total: float | None = Field(default=None, ge=0)
    source_page: int | None = Field(default=None, ge=1)


class APDocumentData(BaseModel):
    transactions: list[APTransaction] = Field(default_factory=list)
    statement_entries: list[APTransaction] = Field(default_factory=list)
    statement_date: str | None = None
    statement_due_date: str | None = None
    statement_balance: float | None = Field(default=None, ge=0)
    account_number: str | None = None


class ReconciliationStatus(StrEnum):
    MATCHED = "matched"
    MISSING_INVOICE = "missing_invoice"
    AMOUNT_MISMATCH = "amount_mismatch"
    UNLISTED_INVOICE = "unlisted_invoice"
    DUPLICATE_INVOICE = "duplicate_invoice"


class ReconciliationEntry(BaseModel):
    invoice_number: str | None = None
    vendor_name: str | None = None
    transaction_date: str | None = None
    property_reference: str | None = None
    buyer: str | None = None
    source_file: str | None = None
    statement_amount: float | None = None
    invoice_amount: float | None = None
    difference: float | None = None
    status: ReconciliationStatus
    needs_property_mapping: bool = False


class ReconciliationSummary(BaseModel):
    batch_id: UUID
    statement_transactions: int = 0
    invoice_transactions: int = 0
    matched: int = 0
    missing_invoices: int = 0
    amount_mismatches: int = 0
    unlisted_invoices: int = 0
    duplicate_invoices: int = 0
    needs_property_mapping: int = 0
    statement_total: float = 0.0
    invoice_total: float = 0.0
    balanced: bool = False
    entries: list[ReconciliationEntry] = Field(default_factory=list)
