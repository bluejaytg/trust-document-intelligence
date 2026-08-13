# T.R.U.S.T. Document Intelligence

Privacy-aware document intelligence for property operations.

> **Document Intelligence perceives and structures. T.R.U.S.T. decides and executes.**

## Current State

This repository now contains:

- **FastAPI backend** (`services/api/`) for batch/document processing, normalization, review, audit, and export.
- **React + TypeScript UI** (`apps/web/`) for upload, batch monitoring, review, correction, audit, and CSV/XLSX export.
- **Local processing mode** that works without AWS.
- **AWS-ready processing code and Terraform** for S3, SQS, SNS, Textract, Comprehend, Bedrock, DynamoDB, Lambda, KMS, and least-privilege IAM.
- **CI validation** for Python 3.11/3.12, Terraform, and the frontend.

**AWS account deployment is intentionally deferred.** The cloud implementation is in the codebase, while local mode remains the default development path.

## Responsibility Boundary

Document Intelligence owns ingestion, duplicate detection, OCR orchestration, privacy sanitization, classification, structured extraction, validation, normalized records, review flags, human correction, audit events, and export.

It does **not** own spend authorization, approval tiers, hard-stop authorization, AppFolio/Yardi execution, vendor dispatch, or invoice approval decisions. Those deterministic decisions belong to the separate T.R.U.S.T. Engine.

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
docs/                     Architecture/security notes
tests/                    Backend tests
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

## Human Review

The review UI can correct backend-supported fields including property, unit, vendor, description, estimated cost, invoice amount, maintenance category, and reviewed status.

The UI does not implement authorization policy. It presents and corrects document intelligence results while the backend remains authoritative.

## Export

CSV and XLSX are generated by the backend. Spreadsheet values are sanitized to reduce formula-injection risk.

## CI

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
```

## Design Rules

- Unknown values remain unknown.
- External system IDs are never invented.
- Privacy transformation happens before generative extraction when required.
- Model output is schema-validated before becoming application state.
- Risk candidates do not become authorization decisions.
- Human corrections take precedence over extraction results.
- AWS and PMS integrations remain replaceable adapters.
- The UI is a client of the backend, not a second decision engine.

## Relationship to T.R.U.S.T. Engine

```text
T.R.U.S.T. Document Intelligence
        ↓
Normalized DocumentPayload / WorkOrderInput
        ↓
T.R.U.S.T. Engine
        ↓
Deterministic authorization / execution / audit
```

This separation keeps probabilistic perception away from deterministic operational authorization.
