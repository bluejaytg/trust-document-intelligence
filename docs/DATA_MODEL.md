# Data Model

The normalized record distinguishes extracted labels from authoritative system IDs.

Examples:

- `property.name` may be extracted from a PDF; `property.external_id` remains null until resolved by AppFolio/Yardi.
- `vendor.name` may be extracted; `vendor.external_id` remains null until system-of-record resolution.
- A document may suggest a risk category, but downstream T.R.U.S.T. policy owns authorization.

See `contracts/normalized-record.schema.json` and the Pydantic models under `services/api/app/models`.
