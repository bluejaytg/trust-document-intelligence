# T.R.U.S.T. Document Intelligence

Privacy-aware property operations document intelligence for batch PDF intake, sanitization, structured extraction, review, export, and downstream T.R.U.S.T. handoff.

## Why this exists

Property operations data is often trapped in invoices, vendor quotes, work orders, resident requests, and inspection reports. This service turns those documents into structured, reviewable operational records before any downstream automation or authorization occurs.

**Document Intelligence perceives and structures. T.R.U.S.T. decides and executes.**

## Current feature: local document-processing pipeline

```text
Authenticated caller
  -> create batch
  -> upload 1-20 PDFs
  -> strict PDF validation
  -> SHA-256 duplicate detection
  -> text extraction
  -> privacy sanitization
  -> document classification
  -> deterministic local extraction
  -> normalized record + confidence/review flags
  -> review/correction
  -> summary
  -> Excel/CSV export
```

The local extractor is intentionally deterministic and replaceable. The AWS milestone swaps in Textract/Comprehend/Bedrock without changing the normalized contract.

## V1 product guardrails

- Up to 20 PDFs per batch
- Up to 10 MB per document
- Up to 25 pages per document
- Up to 100 total pages per batch
- Supported document types: invoice, vendor quote, work order, resident request, inspection report, unknown

## Privacy modes

- `standard`: retain operational fields as extracted.
- `sanitized`: redact configured sensitive resident identifiers before structured extraction.
- `maximum`: apply the sanitized rules plus aggressive resident/address aliasing.

## Zero Trust posture

The local/demo API requires authentication for all document data endpoints. Tenant scope is derived from the authenticated principal rather than request data. Uploads are validated and bounded, raw document text is excluded from audit events, document instructions are treated as untrusted data, and extraction cannot authorize spend or dispatch.

See `docs/ZERO_TRUST.md`.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -e '.[dev]'
cp .env.example .env
```

Set a local API key in `.env`:

```text
DEMO_API_KEY=choose-a-local-secret
```

Run:

```bash
uvicorn services.api.app.main:app --reload
```

Swagger: `http://localhost:8000/docs`

Pass the key on protected routes:

```text
X-API-Key: choose-a-local-secret
```

## API

- `GET /health`
- `POST /v1/batches`
- `GET /v1/batches/{batch_id}`
- `POST /v1/batches/{batch_id}/documents`
- `GET /v1/batches/{batch_id}/documents`
- `GET /v1/batches/{batch_id}/records`
- `GET /v1/batches/{batch_id}/summary`
- `GET /v1/batches/{batch_id}/audit`
- `PATCH /v1/records/{document_id}`
- `GET /v1/batches/{batch_id}/export?format=xlsx`
- `GET /v1/batches/{batch_id}/export?format=csv`

## Important AWS note

Text-based PDFs are parsed locally in this feature. Scanned/image-only PDFs are deliberately marked `ocr_required` rather than guessed. Textract becomes the OCR implementation in the AWS feature.

## Separation from `trust-engine-monorepo`

This repository may nominate a risk category and produce a T.R.U.S.T.-compatible handoff contract. It does not own approval thresholds, hard-stop authorization, vendor dispatch, or invoice approval. Those remain in the T.R.U.S.T. execution engine.
