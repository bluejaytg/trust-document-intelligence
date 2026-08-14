# T.R.U.S.T. Document Intelligence

Privacy-aware document intelligence for property operations.

> **AI reads it. T.R.U.S.T. governs what happens next.**
>
> **Document Intelligence perceives and structures. T.R.U.S.T. decides and executes.**

## Current Status

The repository is now in a working demo state.

- **Local application demo:** ready.
- **AWS document-processing plane:** deployed in `dev` and smoke-tested end to end.
- **AWS smoke result:** synthetic invoice reached `completed` and produced a normalized DynamoDB record.
- **Vendor reconciliation:** implemented for invoices, receipts, and vendor statements.
- **Deterministic review routing:** implemented; model-authored prose no longer determines review state.
- **CI:** Python 3.11, Python 3.12, Terraform static validation, and frontend checks are green on merged work.
- **Frontend cloud-state integration:** not complete yet, so the polished demo should still use `VITE_UPLOAD_MODE=local`.

The AWS processing plane has been proven independently. Do **not** switch the UI to AWS mode until the API can read cloud job/record state from DynamoDB and the frontend AWS upload path has explicit response-error handling.

## What the Product Does

The immediate demo wedge is:

> **Vendor Invoice & Receipt Intelligence for Property Managers**

Drop in vendor statements, invoice PDFs, and receipt PDFs. Document Intelligence separates transactions, extracts invoice and property/job details, reconciles invoices against the monthly vendor statement, flags anything missing or inconsistent, and produces a clean reconciliation export without re-keying the source documents.

The application does **not** authorize spend, dispatch vendors, approve invoices, create checks, or execute payments.

## Run the Demo Now

### Recommended demo path: local UI + local API

Use this path for a customer, partner, interview, or product walkthrough today. It gives you the full upload, review, reconciliation, and export experience without depending on the unfinished cloud-state UI bridge.

### Prerequisites

- Python 3.11+
- Node.js 22+
- Git

Clone the repository and enter it:

```bash
git clone https://github.com/bluejaytg/trust-document-intelligence.git
cd trust-document-intelligence
```

### 1. Configure the backend

Create `.env` from the example:

```bash
cp .env.example .env
```

For a demo, keep AWS processing disabled and set a demo API key:

```text
APP_ENV=development
AUTH_REQUIRED=true
DEMO_API_KEY=trust-demo-local
DEMO_TENANT_ID=demo-tenant
AWS_PROCESSING_ENABLED=false
TEXTRACT_ENABLED=false
COMPREHEND_ENABLED=false
BEDROCK_ENABLED=false
```

Use a different demo key if the repository is being shown outside your own machine.

### 2. Start the FastAPI backend

From the repository root:

```bash
python -m pip install -e '.[dev,aws]'
uvicorn services.api.app.main:app --reload --port 8000
```

Verify:

```text
GET http://localhost:8000/health
```

### 3. Configure the frontend

In a second terminal:

```bash
cd apps/web
cp .env.example .env
```

Set:

```text
VITE_API_BASE_URL=http://localhost:8000
VITE_API_KEY=trust-demo-local
VITE_UPLOAD_MODE=local
```

The frontend key must match `DEMO_API_KEY` in the backend `.env`.

### 4. Start the frontend

```bash
npm ci
npm run dev
```

Open:

```text
http://localhost:5173
```

### 5. Walk through the demo

Use sanitized or customer-authorized documents. Do not commit real customer documents to the repository.

Recommended sequence:

1. Create a batch.
2. Upload invoice/receipt PDFs.
3. Upload the corresponding vendor statement.
4. Show the extracted vendor, invoice number, date, property/job reference, subtotal/tax/total, and source page.
5. Open vendor reconciliation.
6. Show deterministic statuses such as `matched`, `missing_invoice`, `amount_mismatch`, `unlisted_invoice`, `duplicate_invoice`, or property/job mapping review.
7. Correct an exception in human review if useful for the story.
8. Export the reconciliation CSV.
9. Close with the boundary: Document Intelligence creates trusted evidence; the separate T.R.U.S.T. Engine governs authorization and execution.

### Target case-study outcome

For the sanitized Youngblood-style happy-path demo, the acceptance target is:

```text
10 invoice transactions
10 statement rows
10 / 10 matched
$639.01 invoice total
$639.01 statement activity
0 reconciliation exceptions
```

The real source documents should remain outside GitHub.

## AWS Demo / Technical Proof

The AWS backend is deployed and proven, but it is currently a **processing-plane demo**, not the recommended customer-facing UI path.

Current cloud flow:

```text
PDF
  → private SSE-KMS S3
  → intake SQS
  → intake Lambda
  → asynchronous Textract
  → SNS
  → completion SQS
  → completion Lambda
  → privacy sanitization
  → Bedrock structured extraction
  → deterministic AP enrichment/review routing
  → DynamoDB job + normalized record
```

The current Bedrock deployment uses the US geographic inference profile:

```text
us.anthropic.claude-haiku-4-5-20251001-v1:0
```

A successful synthetic smoke test produced:

- terminal document state: `completed`;
- document type: `invoice`;
- invoice number: `SMOKE-1001`;
- invoice amount: `100.00`;
- normalized record persisted in DynamoDB;
- deterministic review routing with no arbitrary LLM review prose.

For redeployment, use **GitHub → Actions → AWS Document Processing Deploy → Run workflow** with `command=plan` or `command=apply`, `environment=dev`, the inference-profile ID above, and the exact allowed Bedrock profile/model ARNs for the AWS account.

See `docs/AWS_DEPLOYMENT_RUNBOOK.md` for the current console-first deployment and smoke-test procedure.

## Known Cloud Integration Gap

The asynchronous AWS workers write document jobs and normalized records to DynamoDB, while the current FastAPI batch/document/record views still use the local repository for the interactive application.

Therefore:

```text
VITE_UPLOAD_MODE=local   ← use for the working UI demo
VITE_UPLOAD_MODE=aws     ← do not enable yet
```

The next cloud integration milestone is:

1. add a DynamoDB-backed/read-through cloud-state adapter to the API;
2. expose cloud-generated jobs and normalized records through the existing `/v1` read contracts;
3. harden the frontend presigned S3 `PUT` error path;
4. smoke-test the full UI → AWS → UI loop;
5. then enable AWS upload mode.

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
- audit events;
- CSV/XLSX export.

Document Intelligence does **not** own:

- spend authorization;
- approval tiers;
- hard-stop authorization decisions;
- vendor dispatch;
- invoice approval;
- payment execution or check creation;
- AppFolio/Yardi operational execution.

Those decisions belong to the separate T.R.U.S.T. Engine.

## Architecture

### Local interactive flow

```text
Authenticated caller
  → Create batch
  → Upload PDF(s)
  → Validate + fingerprint
  → Duplicate detection
  → Extract text
  → Privacy sanitization
  → Classification + structured extraction
  → Normalized record
  → AP transaction enrichment
  → Deterministic reconciliation
  → Deterministic review routing
  → Human correction
  → CSV/XLSX export
```

### AWS processing flow

```text
S3 upload
  → SQS intake
  → Intake Lambda
  → Textract
  → SNS/SQS completion
  → Completion Lambda
  → Comprehend privacy sanitization when required
  → Bedrock structured extraction
  → deterministic AP enrichment/review routing
  → DynamoDB
```

Each PDF is an independent processing job. A batch is an aggregation boundary, not one large model prompt.

## Vendor Reconciliation

Extracted transaction fields include, when available:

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
- statement balance;
- account number.

A multi-page invoice bundle can produce multiple transactions while preserving the source document and page for each transaction.

Reconciliation is deterministic after extraction and can produce:

- `matched`
- `missing_invoice`
- `amount_mismatch`
- `unlisted_invoice`
- `duplicate_invoice`
- property/job mapping exceptions

Invoice number matching is normalized, amounts are verified independently, and unresolved property/job values are reviewed rather than guessed.

See `docs/VENDOR_RECONCILIATION_DEMO.md` for the case-study workflow and acceptance criteria.

## Accounting Handoff

Implemented:

- generic batch CSV;
- generic batch XLSX;
- vendor reconciliation CSV.

Not implemented by design:

- direct QuickBooks integration;
- direct Quicken integration;
- payment execution;
- check creation.

QuickBooks- or Quicken-specific CSV mappings can be added later without changing the document-intelligence core.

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
- split AWS runtime roles;
- private encrypted S3/DynamoDB state;
- DLQs and durable asynchronous processing;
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

`POST /v1/batches/{batch_id}/uploads` is the AWS presigned-upload contract. Keep the frontend in local mode until the cloud-state bridge is complete.

## Repository Layout

```text
apps/web/                 React + TypeScript frontend
services/api/             FastAPI backend
services/aws_runtime/     AWS Lambda handlers/runtime wiring
infra/                    Terraform and AWS bootstrap files
docs/                     Architecture, security, deployment, and demo notes
tests/                    Backend and integration tests
.github/workflows/        CI and AWS deployment workflows
```

## Testing and CI

The repository uses sanitized synthetic fixtures; real customer/vendor documents should not be committed.

Coverage includes:

- local PDF → FastAPI → normalized record → review → export;
- invoice-bundle transaction extraction;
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
- the synthetic `Property / Job` extraction regression that previously produced `/ Job`.

GitHub Actions validates:

1. Python 3.11 — install, lint, tests;
2. Python 3.12 — install, lint, tests;
3. Terraform — format/init/validate;
4. Frontend — install, lint, typecheck, tests, build.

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

Document Intelligence can provide vendor, invoice number, invoice amount, statement amount, property/job reference, source-document references, reconciliation status, and review/confidence evidence. The T.R.U.S.T. Engine can then evaluate that evidence against operational policy without asking an LLM to authorize the outcome.
