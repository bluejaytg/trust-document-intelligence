# Privacy Model

## Modes

### Standard
Retains operational document content for extraction.

### Sanitized
Masks sensitive resident identifiers before generative extraction while retaining operational fields needed for property workflows.

### Maximum
Aggressively replaces identifying values with aliases/placeholders.

## Core rule

Privacy mode must not mean "send raw PII to the model and hide it in the output." For sanitized and maximum modes, production processing must detect/redact configured PII before the generative extraction stage.

## Repository policy

- Never commit real customer PDFs.
- Never commit exported customer spreadsheets.
- Never commit AWS credentials or tokens.
- Only synthetic or deliberately sanitized fixtures belong under `samples/sanitized`.
