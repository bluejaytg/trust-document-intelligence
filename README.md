# T.R.U.S.T. Document Intelligence

Privacy-aware property operations document intelligence for batch PDF intake, OCR, sanitization, structured extraction, review, export, and downstream T.R.U.S.T. handoff.

## Why this exists

Property operations data is often trapped in invoices, vendor quotes, work orders, resident requests, and inspection reports. This service turns those documents into structured, reviewable operational records before any downstream automation or authorization occurs.

**Document Intelligence perceives and structures. T.R.U.S.T. decides and executes.**

## V1 demo flow

```text
Upload 1-20 PDFs
  -> duplicate detection
  -> document classification
  -> OCR/text extraction
  -> optional privacy sanitization
  -> structured extraction
  -> schema validation
  -> confidence/review flags
  -> review table
  -> Excel/CSV export
  -> T.R.U.S.T. next-step handoff
```

## V1 product guardrails

- Up to 20 PDFs per batch
- Up to 10 MB per document
- Up to 25 pages per document
- Up to 100 total pages per batch
- 3-5 documents processed concurrently in production
- Supported document types: invoice, vendor quote, work order, resident request, inspection report, unknown

These are product guardrails, not architectural limits.

## Privacy modes

- `standard`: retain operational fields as extracted.
- `sanitized`: preserve operational context while masking sensitive resident identifiers before generative extraction.
- `maximum`: aggressively replace identifying values with aliases/placeholders.

Sensitive customer documents must never be committed to this repository.

## Repository layout

```text
apps/web/                  Bolt/React client handoff
services/api/              FastAPI application and domain services
contracts/                 JSON contracts for normalized output and TRUST handoff
infra/terraform/           AWS infrastructure placeholders
tests/                     Unit and integration tests
docs/                      Architecture, privacy, data model, and demo documentation
samples/sanitized/         Safe synthetic/sanitized examples only
scripts/                   Local development utilities
```

## Local API setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -e '.[dev]'
uvicorn services.api.app.main:app --reload
```

Then open `http://localhost:8000/docs`.

## Current API scaffold

- `GET /health`
- `POST /v1/batches`
- `GET /v1/batches/{batch_id}`

The initial scaffold intentionally uses mock/local boundaries. AWS S3, Textract, Comprehend, Bedrock, SQS, DynamoDB, and T.R.U.S.T. adapters are isolated behind integration modules so they can be connected without changing the core contracts.

## Target AWS flow

```text
UI -> S3 -> queue -> worker
                 |-> Textract
                 |-> privacy layer
                 |-> Bedrock
                 |-> schema validation
                 -> normalized record -> review/export
```

## Separation from `trust-engine-monorepo`

This repository may identify a candidate risk category or normalize a document into a T.R.U.S.T.-compatible handoff contract. It must not own spend authorization, approval tiers, hard-stop authorization, vendor dispatch, or invoice approval decisions. Those remain in the T.R.U.S.T. execution engine.

## Status

Initial architecture scaffold. No production AWS credentials, customer documents, or live PMS execution are included.