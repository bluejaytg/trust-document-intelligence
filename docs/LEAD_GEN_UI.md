# Lead-Generation UI

## Status

This feature is intentionally isolated on `feature/lead-gen-ui-demo` until the current live demo is complete and frozen.

It does not change the AWS document-processing pipeline, authentication model, reconciliation logic, or exports.

## Goal

Turn the existing working application into a prospect-friendly first experience without weakening the core product message.

Primary message:

> **AI reads the documents. Deterministic T.R.U.S.T. checks decide whether the financial records match.**

The UI should let a property manager understand the value before they need to understand Lambda, SQS, Textract, Bedrock, DynamoDB, or the broader T.R.U.S.T. Engine.

## Implemented in this branch

### Prospect-facing overview

The dashboard now leads with the business outcome:

- turn invoices, receipts, and vendor statements into structured evidence;
- reconcile financial records without re-keying source documents;
- surface exceptions for human review;
- export clean CSV/XLSX data for downstream accounting workflows.

The dashboard includes two clear calls to action:

1. **Test Drive Sample Invoice**
2. **Try Your Own Document**

### Zero-cost sample experience

`/sample` uses static synthetic data and does not call the backend.

The page uses a split-screen presentation:

```text
Synthetic source invoice
        ↓
AI-structured facts
        ↓
Deterministic T.R.U.S.T. checks
        ↓
Matched / exception result
```

This allows unlimited prospect exploration without creating Textract or Bedrock cost.

### Clear AI boundary

The UI explicitly explains that the model performs document understanding and structured extraction, while reconciliation and financial match decisions are deterministic after extraction.

## Deliberately deferred

The following conversion controls are not implemented yet because they require real server-side enforcement rather than presentation-only controls:

- work-email lead capture;
- anonymous upload quotas;
- per-email document/page caps;
- rate limiting;
- IP/cookie abuse signals;
- gated exports;
- automated lead notifications;
- document retention/deletion controls for a public self-service funnel.

Do not implement a frontend-only email gate that appears to capture a lead but does not persist it.

## Recommended next conversion phase

When the current demo is complete and BlueJay is ready to expose self-service uploads publicly:

```text
Landing page
    ↓
Unlimited synthetic sample
    ↓
Try Your Own Document
    ↓
Work email + authorized-use notice
    ↓
Server creates lead/evaluation identity
    ↓
1 controlled upload (page/file quota)
    ↓
Full visible extraction/reconciliation result
    ↓
Export or batch processing conversion
    ↓
Book workflow assessment / pilot
```

### Backend requirements

Add a small lead/evaluation service before enabling public anonymous processing. It should enforce limits server-side and should not depend on browser cookies as the primary control.

Suggested controls:

- evaluation identifier tied to verified email;
- maximum files per evaluation;
- maximum pages and bytes per file;
- request rate limit;
- processing-cost ceiling;
- retention/deletion policy;
- consent/authorized-use acknowledgement;
- audit event for evaluation creation and upload use.

## Demo safety

Until this branch is intentionally merged:

- the current Bolt production build remains unchanged;
- the current AWS backend remains unchanged;
- no new AWS resources are required;
- no demo API-key changes are required;
- no document processing behavior changes.

Before merging this branch, run the frontend CI suite and review the prospect flow in Bolt preview. After merge, allow the existing frontend mirror workflow to refresh `bolt-ui-mirror`, preview it in Bolt, and publish only after the current live demo has been preserved.
