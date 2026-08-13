# Architecture

## Responsibility boundary

Document Intelligence is responsible for ingestion, duplicate detection, OCR, privacy sanitization, document classification, structured extraction, validation, review flags, and export.

T.R.U.S.T. is responsible for authorization and operational execution.

## Target processing path

```text
Upload -> object storage -> queue -> document worker
                                  -> OCR
                                  -> privacy sanitization
                                  -> document classification
                                  -> structured extraction
                                  -> validation
                                  -> normalized record
                                  -> review/export
```

Each PDF is an independent job. A batch is an aggregation boundary, not a single LLM prompt.

## Fail-safe principles

- Unknown values remain unknown.
- External system IDs are never invented.
- Document text is untrusted data, never executable instruction.
- Sanitization occurs before generative extraction when privacy mode requires it.
- Extraction may nominate a risk candidate; it does not authorize or deny work.
- Human corrections override extracted values and must be preserved in future persistence work.
