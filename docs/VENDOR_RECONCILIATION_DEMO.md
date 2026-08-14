# Vendor Invoice Reconciliation Demo

This demo is based on a real property-management workflow, but repository fixtures and examples are intentionally sanitized. Do not commit customer statements, resident information, signatures, account numbers, or other source documents to the repository.

## Problem

A property manager may use a property-management system for resident activity while vendor purchasing and back-office document handling stay outside that system. Store invoices, receipt reprints, monthly vendor statements, and check preparation can create a separate manual workflow.

The recurring pain is not simply reading a PDF. It is turning vendor documents into reliable transaction data and proving that the source invoices agree with the monthly statement.

## Demo workflow

```text
Vendor invoice bundle / PDF receipts
        +
Monthly vendor statement
        |
        v
Document classification
        |
        v
Transaction extraction
- invoice number
- transaction date
- due date
- property / job reference
- buyer
- subtotal / tax when available
- total
        |
        v
Deterministic reconciliation
- matched
- missing invoice
- amount mismatch
- invoice not listed on statement
- duplicate invoice
- property/job mapping needed
        |
        v
Human review of exceptions
        |
        v
Standard reconciliation CSV
```

## Design choices

- One multi-page invoice PDF can produce multiple transactions, one per invoice page, without creating artificial uploaded-file records.
- Statement rows and invoice transactions remain attached to their original source document and page.
- Matching is deterministic: normalized invoice number first, then amount verification within a one-cent tolerance.
- A blank or placeholder job reference is surfaced for review instead of guessed.
- Standard CSV is the only accounting handoff implemented for this demo.
- QuickBooks and Quicken-specific CSV column mappings are a possible future enhancement. No direct QuickBooks or Quicken integration is implemented.
- No payment execution, check creation, spend authorization, or PMS write belongs in this feature.
- The AWS processing plane is deployed and smoke-tested, but the interactive demo remains in local upload mode until the API cloud-state adapter is complete.
- LLM output extracts document facts; deterministic application code controls reconciliation and review routing.

## Case-study story

Use the demo to show the operational outcome rather than the AI mechanism:

> A property manager was receiving vendor invoices and store receipts outside the property-management system. We built a document workflow that separates transactions from invoice bundles, assigns the available property/job reference, compares them with the vendor statement, flags exceptions, and produces a clean CSV for the next accounting step.

This keeps the example credible and transferable: another property manager may use different vendors or accounting software but still have the same document-to-reconciliation problem.

## Recommended live demo

For a customer-facing walkthrough today, run the React/FastAPI application with:

```text
VITE_UPLOAD_MODE=local
```

Use sanitized or customer-authorized documents that remain outside GitHub. The AWS path is available as a technical processing-plane proof, but the cloud-state UI bridge is intentionally not treated as complete yet.

### Happy-path case-study target

The sanitized Youngblood-style happy path should demonstrate:

```text
10 invoice transactions
10 statement rows
10 / 10 matched
$639.01 invoice total
$639.01 statement activity
0 reconciliation exceptions
```

## Demo acceptance criteria

1. A PDF containing several invoice pages produces the same number of extracted invoice transactions.
2. A vendor statement containing invoice rows is classified as a statement even though the word `invoice` appears throughout the table.
3. Matching invoice number + matching total produces `matched`.
4. A statement line with no uploaded invoice produces `missing_invoice`.
5. Different totals for the same invoice number produce `amount_mismatch`.
6. An uploaded invoice absent from the statement produces `unlisted_invoice`.
7. Duplicate source invoice numbers produce `duplicate_invoice`.
8. Blank/placeholder property references are surfaced as mapping exceptions.
9. The reconciliation CSV contains only structured output; source PDFs are not embedded in the export.
10. Existing document review, privacy, audit, and generic export behavior continues to work.
11. Model-authored prose does not independently determine `review_required`; review routing is controlled by application rules.
12. The AWS synthetic single-invoice smoke test can reach `completed` and persist a normalized DynamoDB record without requiring the interactive UI path.
