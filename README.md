# T.R.U.S.T. Document Intelligence

Privacy-aware document intelligence for property operations.

> **AI reads it. T.R.U.S.T. governs what happens next.**
>
> **Document Intelligence perceives and structures. T.R.U.S.T. decides and executes.**

## Current Status

T.R.U.S.T. Document Intelligence is now running as a live end-to-end demo.

- **React/Vite frontend:** working and ready to publish through Bolt Hosting.
- **Frontend source of truth:** `apps/web` on `main`.
- **Bolt mirror:** `bolt-ui-mirror`, refreshed automatically from `apps/web` by GitHub Actions.
- **Public API bridge:** deployed to AWS Lambda Function URL in `dev`.
- **Cloud state:** FastAPI reads and writes the deployed DynamoDB-backed batch/document state.
- **AWS processing plane:** deployed and smoke-tested end to end.
- **Browser upload path:** presigned S3 PUT with SigV4 and SSE-KMS.
- **Textract + Bedrock:** working in the live pipeline.
- **Vendor reconciliation:** working for invoices, receipts, and vendor statements.
- **Multi-invoice PDFs:** one source PDF can produce multiple invoice transactions and export one row per invoice.
- **Exports:** generic CSV, generic XLSX, and vendor reconciliation CSV are working.
- **CI:** Python 3.11, Python 3.12, Terraform validation, and frontend checks are green.

The current deployment is a **demo/pilot environment**, not a production authentication model. The frontend uses a dedicated demo API key and that key must be treated as browser-visible and rotated when appropriate.

## What the Product Does

The immediate product wedge is:

> **Vendor Invoice & Receipt Intelligence for Property Managers**

Property teams upload invoice/receipt PDFs and vendor statements. T.R.U.S.T. Document Intelligence:

1. validates and stores the source PDF;
2. extracts text with AWS Textract;
3. applies the configured privacy mode;
4. classifies the document;
5. uses Bedrock for structured extraction;
6. deterministically extracts accounts-payable transaction details;
7. reconciles invoice transactions against vendor statement lines;
8. routes exceptions to review using deterministic rules;
9. exposes the result through the FastAPI cloud-state bridge; and
10. exports clean CSV/XLSX evidence for downstream accounting workflows.

The application does **not** authorize spend, dispatch vendors, approve invoices, create checks, or execute payments. Those decisions belong to the separate T.R.U.S.T. Engine.

## Live Demo Architecture

```text
Bolt-hosted React UI
        ↓ HTTPS
AWS Lambda Function URL
        ↓
FastAPI cloud-state bridge
        ↓
Create batch / issue presigned upload
        ↓
Private SSE-KMS S3
        ↓
Intake SQS
        ↓
Intake Lambda
        ↓
AWS Textract
        ↓
SNS → Completion SQS
        ↓
Completion Lambda
        ↓
Privacy sanitization
        ↓
Bedrock structured extraction
        ↓
Deterministic AP enrichment + review routing
        ↓
DynamoDB
        ↓
FastAPI cloud-state reads
        ↓
React polling / reconciliation / export
```

Each uploaded PDF remains an independent source document and processing job. A batch is an aggregation boundary, not one large model prompt.

## Demo Walkthrough

Recommended sequence:

1. Create a new batch.
2. Select a privacy mode such as `sanitized`.
3. Upload invoice/receipt PDF(s).
4. Upload the corresponding vendor statement.
5. Watch the document state update through the live AWS pipeline.
6. Show extracted vendor, invoice number, date, property/job reference, amount, and source page.
7. Open Vendor Reconciliation.
8. Show deterministic statuses such as:
   - `matched`
   - `missing_invoice`
   - `amount_mismatch`
   - `unlisted_invoice`
   - `duplicate_invoice`
   - property/job mapping review
9. Export the reconciliation CSV or batch CSV/XLSX.
10. Close with the product boundary: Document Intelligence creates trusted evidence; the T.R.U.S.T. Engine governs authorization and execution.

### Happy-path acceptance target

For the sanitized Youngblood-style demo case:

```text
10 invoice transactions
10 statement rows
10 / 10 matched
$639.01 invoice total
$639.01 statement activity
0 reconciliation exceptions
```

Real source documents should remain outside GitHub.

## Multi-Invoice PDF Handling

A single source PDF may contain multiple independent invoices. The extraction layer stores those as separate AP transactions while preserving the original source document.

For example:

```text
Reprints-10-2606-210061.pdf
        ├── page 1  → invoice transaction 1
        ├── page 2  → invoice transaction 2
        ├── page 3  → invoice transaction 3
        ├── ...
        └── page 10 → invoice transaction 10
```

The generic CSV/XLSX export now emits **one row per detected invoice/receipt transaction** rather than collapsing the whole PDF into one aggregate row.

Transaction-level export fields include, when available:

- source file;
- document type;
- invoice number;
- transaction date;
- property/job reference;
- unit;
- vendor;
- buyer;
- category;
- risk category;
- description;
- estimated cost;
- invoice amount;
- privacy mode;
- confidence;
- review-required state; and
- source page.

Vendor statements and non-AP documents remain represented at the source-document level in the generic export.

## Vendor Reconciliation

The AP extraction layer can capture:

- vendor;
- invoice number;
- transaction date;
- due date;
- property/job/customer-PO reference;
- buyer;
- subtotal;
- sales tax;
- total;
- source page;
- statement date;
- statement balance; and
- account number.

Reconciliation is deterministic after extraction.

Invoice-number keys are normalized, amount comparisons use a fixed tolerance, duplicate invoice candidates are surfaced, and unresolved property/job references are routed to review instead of being guessed.

See `docs/VENDOR_RECONCILIATION_DEMO.md` for the case-study workflow and acceptance criteria.

## AWS Deployment

The AWS environment is deployed through GitHub Actions using OIDC. No long-lived AWS access keys are required in the repository.

The current Bedrock deployment uses:

```text
us.anthropic.claude-haiku-4-5-20251001-v1:0
```

Deploy through:

```text
GitHub
→ Actions
→ AWS Document Processing Deploy
→ Run workflow
```

Use `command=plan` to inspect changes and `command=apply` to deploy after review.

The deployment creates/updates the API Lambda and worker runtime package and exposes Terraform outputs including `api_base_url`.

See `docs/AWS_DEPLOYMENT_RUNBOOK.md` for the console-first deployment, smoke-test, and rollback procedure.

## Frontend / Bolt Workflow

`main` remains the engineering source of truth.

```text
feature branch
      ↓
GitHub main
      ↓
apps/web
      ↓
Sync Bolt UI Mirror workflow
      ↓
bolt-ui-mirror
      ↓
Bolt Preview / Publish
```

Do not use `bolt-ui-mirror` as the primary development branch. It exists so Bolt can consume a frontend-only repository shape without importing the full monorepo.

The frontend AWS-mode environment requires:

```text
VITE_API_BASE_URL=<terraform api_base_url>
VITE_API_KEY=<dedicated demo API key>
VITE_UPLOAD_MODE=aws
```

`VITE_API_KEY` is shipped to the browser by Vite. It is acceptable only as a temporary demo gate and must not be treated as a production secret.

## Responsibility Boundary

Document Intelligence owns:

- document intake and validation;
- OCR/text extraction orchestration;
- privacy sanitization;
- classification;
- structured extraction;
- duplicate detection;
- invoice/receipt/vendor-statement transaction extraction;
- deterministic document reconciliation;
- deterministic confidence/review flags;
- human correction;
- audit events; and
- CSV/XLSX export.

Document Intelligence does **not** own:

- spend authorization;
- approval tiers;
- hard-stop authorization decisions;
- vendor dispatch;
- invoice approval;
- payment execution or check creation; or
- AppFolio/Yardi operational execution.

Those decisions belong to the separate T.R.U.S.T. Engine.

## Zero Trust Design

Key controls include:

- deny-by-default data-bearing APIs;
- server-derived tenant identity;
- tenant-scoped reads/writes;
- strict PDF filename, MIME, signature, size, and page validation;
- SHA-256 duplicate detection;
- untrusted-document prompt boundaries;
- prompt-injection/security observations separated from execution;
- privacy sanitization before generative extraction when required;
- no invented external-system identifiers;
- deterministic review routing rather than model-authored review decisions;
- audit events that exclude raw PDF text;
- private SSE-KMS S3 storage;
- DynamoDB-backed state;
- split AWS runtime roles;
- SQS/SNS asynchronous processing with DLQs;
- SigV4 browser uploads for SSE-KMS objects; and
- GitHub OIDC deployment with no long-lived AWS keys.

See `docs/ZERO_TRUST.md` for deeper design notes.

## Supported Document Types

- `invoice`
- `receipt`
- `vendor_statement`
- `vendor_quote`
- `work_order`
- `resident_request`
- `inspection_report`
- `unknown`

Unknown or incomplete records fail into review rather than being silently treated as authoritative.

## Core API

Business endpoints use `/v1`:

```text
POST  /v1/batches
GET   /v1/batches/{batch_id}
POST  /v1/batches/{batch_id}/documents
GET   /v1/batches/{batch_id}/documents
GET   /v1/batches/{batch_id}/records
GET   /v1/batches/{batch_id}/summary
GET   /v1/batches/{batch_id}/reconciliation
GET   /v1/batches/{batch_id}/reconciliation/export
GET   /v1/batches/{batch_id}/audit
PATCH /v1/records/{document_id}
GET   /v1/batches/{batch_id}/export?format=xlsx
GET   /v1/batches/{batch_id}/export?format=csv
POST  /v1/batches/{batch_id}/uploads
```

`POST /v1/batches/{batch_id}/uploads` returns the AWS presigned-upload contract used by the browser in `VITE_UPLOAD_MODE=aws`.

## Local Development

A local mode remains available for development and deterministic integration testing.

Backend:

```bash
cp .env.example .env
python -m pip install -e '.[dev,aws]'
uvicorn services.api.app.main:app --reload --port 8000
```

Frontend:

```bash
cd apps/web
cp .env.example .env
npm ci
npm run dev
```

For local mode, use matching backend/frontend demo keys and set:

```text
VITE_API_BASE_URL=http://localhost:8000
VITE_UPLOAD_MODE=local
```

## Repository Layout

```text
apps/web/                 React + TypeScript frontend
services/api/             FastAPI backend and cloud-state API
services/aws_runtime/     AWS Lambda handlers/runtime wiring
infra/                    Terraform and AWS bootstrap files
docs/                     Architecture, security, deployment, and demo notes
tests/                    Backend, integration, and regression tests
.github/workflows/        CI, AWS deployment, and Bolt mirror sync
```

## Testing and CI

The repository uses sanitized synthetic fixtures. Real customer/vendor documents should not be committed.

Coverage includes:

- local PDF → FastAPI → normalized record → review → export;
- live-cloud API contracts;
- invoice-bundle transaction extraction;
- multi-invoice PDF export flattening;
- vendor-statement classification;
- multiple statement row shapes;
- exact reconciliation matches;
- missing invoices;
- amount mismatches;
- duplicate/unlisted invoices;
- property/job mapping exceptions;
- AWS worker idempotency and PII-safe logging;
- Bedrock structured-output handling;
- DynamoDB numeric serialization;
- deterministic review routing;
- presigned S3 SigV4 behavior; and
- the synthetic `Property / Job` regression that previously produced `/ Job`.

GitHub Actions validates:

1. Python 3.11 — install, lint, tests;
2. Python 3.12 — install, lint, tests;
3. Terraform — format/init/validate; and
4. Frontend — install, lint, typecheck, tests, build.

## Accounting Handoff

Implemented:

- generic batch CSV;
- generic batch XLSX;
- vendor reconciliation CSV.

Not implemented by design:

- direct QuickBooks integration;
- direct Quicken integration;
- payment execution; and
- check creation.

QuickBooks- or Quicken-specific CSV mappings can be added later without changing the document-intelligence core.

## Design Rules

- Unknown values remain unknown.
- External system IDs are never invented.
- Privacy transformation happens before generative extraction when required.
- Model output is schema-validated before becoming application state.
- LLM output does not decide financial authorization or human-review policy.
- Reconciliation is deterministic after extraction.
- Property/job mappings are reviewed rather than guessed when unresolved.
- Human corrections take precedence over extraction results.
- AWS and PMS integrations remain replaceable adapters.
- The UI is a client of the backend, not a second decision engine.
- Document Intelligence never authorizes or executes payment.

## Relationship to T.R.U.S.T. Engine

```text
T.R.U.S.T. Document Intelligence
        ↓
Normalized document + reconciliation evidence
        ↓
T.R.U.S.T. Engine
        ↓
Deterministic authorization / execution / audit
```

Document Intelligence provides trusted evidence such as vendor, invoice number, invoice amount, statement amount, property/job reference, source-document references, reconciliation status, and confidence/review evidence.

The separate T.R.U.S.T. Engine can evaluate that evidence against operational policy without asking an LLM to authorize the outcome.

## Next Milestone After the Demo

The next target is **pilot-ready**, not more demo features.

Priority work after the demo:

1. replace the browser-visible demo API key with production authentication/authorization;
2. add explicit users/organizations and stronger tenant isolation controls;
3. create separate staging/production environments;
4. harden observability, rate limiting, backup/recovery, and audit retention;
5. expand reconciliation edge-case tests with real-world sanitized fixtures; and
6. run a measured pilot with a property-management operator before widening into AppFolio/Yardi execution.
