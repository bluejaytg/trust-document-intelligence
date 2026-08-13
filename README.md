# T.R.U.S.T. Document Intelligence

Privacy-aware document intelligence for property operations.

> **Document Intelligence perceives and structures. T.R.U.S.T. decides and executes.**

## Current State

This repository contains:

- **FastAPI backend** (`services/api/`) for batch/document processing, normalization, review, audit, reconciliation, and export.
- **React + TypeScript UI** (`apps/web/`) for upload, batch monitoring, review, correction, audit, vendor reconciliation, and export.
- **Local processing mode** that works without AWS.
- **Vendor invoice / receipt reconciliation** for extracting transaction data and comparing it with monthly vendor statements.
- **AWS-ready processing code and Terraform** for S3, SQS, SNS, Textract, Comprehend, Bedrock, DynamoDB, Lambda, KMS, and least-privilege IAM.
- **CI validation** for Python 3.11/3.12, Terraform, and the frontend.

**AWS account deployment is intentionally deferred.** The cloud implementation is present in the codebase while local mode remains the default development and demo path.

## Problem This Solves

Property-management teams may use a PMS for resident activity while vendor purchasing and back-office document handling remain outside that system. Store invoices, receipt reprints, invoice bundles, and monthly vendor statements can create a separate manual workflow that requires repeated re-keying and reconciliation.

Document Intelligence turns those documents into structured evidence:

```text
Vendor invoices / receipt reprints
        +
Monthly vendor statement
        |
        v
Document classification
        |
        v
Transaction extraction
        |
        v
Deterministic reconciliation
        |
        v
Human review of exceptions
        |
        v
Structured CSV / XLSX output
```

The application does **not** execute payments or make financial authorization decisions.

## Responsibility Boundary

Document Intelligence owns:

- ingestion and file validation;
- duplicate detection;
- OCR / text extraction orchestration;
- privacy sanitization;
- document classification;
- structured extraction;
- invoice / receipt transaction extraction;
- vendor-statement extraction;
- deterministic document reconciliation;
- confidence and review flags;
- human correction;
- audit events;
- CSV/XLSX export.

It does **not** own:

- spend authorization;
- approval tiers;
- hard-stop authorization decisions;
- payment execution or check creation;
- vendor dispatch;
- AppFolio/Yardi execution;
- invoice approval decisions.

Those deterministic operational decisions belong to the separate T.R.U.S.T. Engine.

## Architecture

### Local Flow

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
  → Invoice / receipt / statement transaction extraction
  → Deterministic reconciliation
  → Confidence / risk / security flags
  → Human review
  → CSV/XLSX export
```

### AWS Flow

```text
Authenticated caller
  → Presigned S3 upload
  → SQS intake
  → Intake Lambda
  → Async Textract
  → SNS completion metadata
  → SQS completion
  → Completion Lambda
  → Comprehend privacy redaction
  → Bedrock structured extraction
  → Schema validation
  → DynamoDB
  → Review / export / future T.R.U.S.T. handoff
```

Each PDF is an independent processing job. A batch is an aggregation boundary, not one large model prompt.

## Vendor Reconciliation

The reconciliation feature is designed around a common property-management back-office workflow: invoices and store receipts arrive separately from a monthly vendor statement, and staff must prove that the source documents agree before moving data into the next accounting step.

### Extracted transaction fields

When available, the local pipeline can structure:

- vendor;
- invoice number;
- transaction date;
- due date;
- property / job / customer-PO reference;
- buyer;
- subtotal;
- sales tax;
- total;
- source page;
- statement date;
- statement balance;
- account number.

A multi-page invoice bundle can produce multiple transactions while keeping each transaction tied to its original source document and page.

### Deterministic reconciliation statuses

Reconciliation uses structured fields rather than LLM judgment to produce:

- `matched`
- `missing_invoice`
- `amount_mismatch`
- `unlisted_invoice`
- `duplicate_invoice`
- property/job mapping exceptions

Invoice numbers are normalized for matching, amounts are independently verified, and vendor context is included so identical invoice numbers from different vendors do not cross-match.

Blank or placeholder property references are surfaced for human review instead of guessed.

See `docs/VENDOR_RECONCILIATION_DEMO.md` for the sanitized case-study workflow and acceptance criteria.

## Accounting Handoff

The implemented accounting handoff remains intentionally lean:

- **Generic batch CSV** — implemented
- **Generic batch XLSX** — implemented
- **Vendor reconciliation CSV** — implemented
- **QuickBooks-specific CSV mapping** — future option, not implemented
- **Quicken-specific CSV mapping** — future option, not implemented
- **Direct QuickBooks / Quicken integration** — not implemented

This keeps the core product accounting-system neutral while still allowing a clean CSV to be imported or mapped downstream when a customer requires it.

## Zero Trust Design

Key controls include:

- deny-by-default access on data-bearing APIs;
- server-derived tenant identity;
- tenant-scoped reads and writes;
- strict PDF filename, MIME, signature, size, and page validation;
- SHA-256 duplicate detection;
- document content treated as untrusted data;
- prompt-injection-like instructions surfaced as security flags;
- privacy sanitization before generative extraction when required;
- no invented external-system identifiers;
- risk extraction separated from operational authorization;
- audit events that exclude raw PDF text;
- explicit human correction and review;
- split AWS runtime roles by responsibility;
- private encrypted cloud storage and durable queue/state handling;
- GitHub OIDC-based AWS deployment.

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

## Repository Layout

```text
apps/web/                 React + TypeScript frontend
services/api/             FastAPI backend
services/api/app/aws/     AWS adapters and orchestration
infra/                    Terraform and AWS bootstrap files
docs/                     Architecture, security, and demo notes
tests/                    Backend and integration tests
.github/workflows/        CI/deployment workflows
```

## Backend Quick Start

Python 3.11+ is required.

```bash
python -m pip install -e '.[dev,aws]'
uvicorn services.api.app.main:app --reload --port 8000
```

Health endpoint:

```text
GET /health
```

The backend package version is currently `0.3.0`.

## Core API

Business endpoints use `/v1`.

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

`POST /v1/batches/{batch_id}/uploads` is the AWS presigned-upload contract and is only used when AWS mode is enabled.

## Frontend Quick Start

```bash
cd apps/web
cp .env.example .env
npm ci
npm run dev
```

Default local environment:

```text
VITE_API_BASE_URL=http://localhost:8000
VITE_API_KEY=
VITE_UPLOAD_MODE=local
```

The frontend normally runs at `http://localhost:5173`.

### Frontend Commands

```bash
npm run lint
npm run typecheck
npm test
npm run build
```

## Upload Modes

### Local — Default

```text
VITE_UPLOAD_MODE=local
```

PDFs are uploaded individually to:

```text
POST /v1/batches/{batch_id}/documents
```

using `multipart/form-data`.

### AWS — Deployment Deferred

```text
VITE_UPLOAD_MODE=aws
```

The UI requests an upload intent from `/v1/batches/{batch_id}/uploads`, uploads the PDF to the returned short-lived S3 URL, and lets the backend cloud pipeline process it asynchronously.

Keep local mode as the default until the AWS deployment and cloud-state read path have been smoke-tested end to end.

## Human Review

The review UI can correct backend-supported fields including property, unit, vendor, description, estimated cost, invoice amount, maintenance category, and reviewed status.

Vendor reconciliation surfaces missing invoices, amount mismatches, duplicates, unmatched invoice records, and unresolved property/job references for review.

The UI does not implement authorization policy. It presents and corrects document intelligence results while the backend remains authoritative.

## Export

CSV and XLSX are generated by the backend. Spreadsheet values are sanitized to reduce formula-injection risk.

The reconciliation workflow has its own CSV endpoint so the structured vendor comparison can be handed to an accounting workflow without embedding source PDFs or implementing payment execution.

## Testing and CI

The test suite includes sanitized synthetic fixtures rather than committing real customer/vendor documents.

Coverage includes:

- local PDF → FastAPI → normalized record → review → export;
- invoice-bundle transaction extraction;
- vendor-statement classification;
- multiple statement row shapes;
- exact reconciliation matches;
- missing invoices;
- amount mismatches;
- duplicate/unlisted invoice behavior;
- property/job mapping exceptions;
- API-level vendor-month reconciliation and CSV export.

GitHub Actions validates four areas:

1. **Python 3.11** — install, lint, tests
2. **Python 3.12** — install, lint, tests
3. **Terraform Static** — format, init without backend, validate
4. **Frontend** — Node 22, `npm ci`, lint, typecheck, tests, production build

## AWS Deployment Status

AWS application code and infrastructure definitions are present, but account deployment is being completed later.

Planned sequence:

```text
GitHub OIDC bootstrap
  → repository deployment variables
  → Terraform plan
  → Terraform apply
  → synthetic PDF smoke test
  → S3 → Textract → Comprehend → Bedrock → DynamoDB validation
  → verify API cloud-state read path
  → enable frontend AWS upload mode
```

The deployment runbook should be followed before switching `VITE_UPLOAD_MODE` from `local` to `aws`.

## Design Rules

- Unknown values remain unknown.
- External system IDs are never invented.
- Privacy transformation happens before generative extraction when required.
- Model output is schema-validated before becoming application state.
- Reconciliation is deterministic after extraction.
- Property/job mappings are reviewed rather than guessed when unresolved.
- Risk candidates do not become authorization decisions.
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

Document Intelligence can provide structured evidence such as vendor, invoice number, invoice amount, statement amount, property/job reference, source-document references, reconciliation status, and review/confidence flags. T.R.U.S.T. can then evaluate that evidence against operational policy.

This separation keeps probabilistic perception and document processing away from deterministic authorization and execution.
