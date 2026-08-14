# AWS Document Processing Deployment Runbook

This is the current console-first runbook for the T.R.U.S.T. Document Intelligence AWS processing plane.

> Document Intelligence perceives and structures. T.R.U.S.T. decides and executes.

## Current status

The `dev` environment has been deployed successfully and the asynchronous AWS processing path has passed an end-to-end synthetic invoice smoke test.

Confirmed path:

```text
S3
→ intake SQS
→ intake Lambda
→ Textract
→ SNS
→ completion SQS
→ completion Lambda
→ privacy sanitization
→ Bedrock structured extraction
→ deterministic AP enrichment/review routing
→ DynamoDB
→ completed
```

The working Bedrock inference profile is:

```text
us.anthropic.claude-haiku-4-5-20251001-v1:0
```

The frontend should remain in `VITE_UPLOAD_MODE=local` until the FastAPI cloud-state adapter and frontend presigned-upload error handling are complete.

## One-time bootstrap

The bootstrap stack is already deployed for the current dev account. Do not recreate or delete it during normal application deployments.

Bootstrap resources provide:

- GitHub Actions OIDC trust;
- the GitHub deployment IAM role;
- the Terraform remote-state S3 bucket.

The GitHub `dev` Environment must contain:

```text
AWS_DEPLOY_ROLE_ARN
TF_STATE_BUCKET
AWS_REGION=us-east-1
```

Do not store `AWS_ACCESS_KEY_ID` or `AWS_SECRET_ACCESS_KEY` in GitHub. Deployment uses short-lived OIDC credentials.

## Deploy from GitHub Actions

Open:

```text
GitHub
→ Actions
→ AWS Document Processing Deploy
→ Run workflow
```

Use branch:

```text
main
```

Inputs:

```text
command: plan or apply
environment: dev
bedrock_model_id: us.anthropic.claude-haiku-4-5-20251001-v1:0
bedrock_invoke_resources_csv: <exact inference-profile ARN plus exact destination model ARNs>
```

The allowed resources must remain exact ARNs. Do not replace them with `*` to make deployment easier.

The workflow builds the Python Lambda runtime, verifies handler imports, assumes the AWS role with GitHub OIDC, initializes Terraform remote state, validates Terraform, creates a plan, and applies it when `command=apply`.

## Current runtime architecture

```text
PDF upload
  → private SSE-KMS S3
  → SQS intake
  → intake Lambda
  → asynchronous Textract analysis
  → SNS completion event
  → completion SQS
  → completion Lambda
  → Comprehend sanitization when required
  → Bedrock structured extraction
  → deterministic AP enrichment
  → deterministic review routing
  → DynamoDB job + normalized record
```

Infrastructure includes:

- private S3 with Block Public Access;
- KMS encryption;
- DynamoDB with KMS/PITR/TTL;
- intake and completion SQS queues plus DLQs;
- Textract SNS completion;
- separate intake/completion Lambda roles;
- GitHub OIDC deployment;
- exact Bedrock IAM resource scoping.

Lambda reserved concurrency is not pinned. Queue event-source mappings provide concurrency control.

## Console-first smoke test

Use synthetic data for infrastructure validation. Do not use resident PII or commit customer documents to GitHub.

### 1. Create IDs

Generate a new batch UUID and document UUID using any UUID generator.

Use a fresh pair for every new smoke test.

### 2. Upload through the S3 console

Open the deployed document bucket and upload a PDF using this exact key structure:

```text
tenants/<tenant-id>/batches/<batch-uuid>/documents/<document-uuid>/<filename.pdf>
```

Example shape:

```text
tenants/smoke-test/batches/<batch-uuid>/documents/<document-uuid>/trust-aws-smoke-test-invoice.pdf
```

Add object metadata:

```text
privacy-mode = sanitized
```

The bucket already supplies the configured encryption controls.

### 3. Verify the document job in DynamoDB

Open:

```text
DynamoDB
→ Tables
→ trust-document-intelligence-dev-state
→ Explore table items
```

Find:

```text
pk = TENANT#<tenant-id>
sk = DOC#<document-uuid>
```

Expected lifecycle states include:

```text
uploaded
textract_started
sanitizing
extracting
review_required | completed
failed
```

A valid happy-path synthetic invoice should reach `completed` when no deterministic review condition is present.

### 4. Verify the normalized record

Find:

```text
pk = TENANT#<tenant-id>
sk = RECORD#<document-uuid>
```

Confirm the normalized record includes the expected structured fields, such as:

- `document_type`;
- vendor;
- invoice number;
- invoice amount;
- property/job reference;
- unit;
- description;
- confidence;
- AP transaction data;
- deterministic review status.

### 5. Inspect CloudWatch only when needed

Use the intake and completion Lambda log groups. Successful invocations should show normal `START`, `END`, and `REPORT` entries without `worker_failure`.

Worker diagnostics intentionally avoid raw OCR/document text and raw exception messages that could contain sensitive data.

### 6. Check DLQs

Verify intake and completion DLQs have no unexpected messages after a successful smoke test.

## Proven fixes from the first deployment

The current mainline includes the AWS fixes discovered during end-to-end testing:

- GitHub OIDC subject/trust correction;
- Terraform IAM role-read permissions;
- Lambda/SQS concurrency correction;
- PII-safe worker failure logging;
- Textract idempotency token scoped to bucket/object/content;
- DynamoDB customer-managed KMS access for the completion worker;
- Bedrock structured-output schema compatibility;
- Bedrock US inference-profile routing;
- DynamoDB `Decimal` serialization for nested numeric records;
- property/job label-fragment rejection;
- deterministic review routing rather than LLM-authored review prose.

## Important UI/API boundary

The AWS workers persist jobs and normalized records to DynamoDB. The current interactive FastAPI batch/document/record views still use the local repository.

That means the AWS processing plane is proven, but this is not yet the supported customer-facing UI route.

For a polished demo today, use:

```text
VITE_UPLOAD_MODE=local
```

Do not enable:

```text
VITE_UPLOAD_MODE=aws
```

until all of these are complete:

1. DynamoDB-backed/read-through cloud-state API adapter;
2. cloud jobs/records surfaced through existing `/v1` read endpoints;
3. explicit frontend error handling for the presigned S3 `PUT`;
4. full UI → AWS → UI smoke test.

## Redeployment rule

Deploy only from `main` after CI is green. Use the existing GitHub workflow and the same Terraform state. Do not manually upload Lambda ZIPs or hand-edit Terraform-owned AWS resources unless performing deliberate recovery.

## Exit criteria for future AWS changes

A future AWS change is considered verified only when:

- CI is green;
- Terraform plan contains only intended changes;
- apply succeeds;
- a fresh PDF reaches `completed` or an expected deterministic `review_required` state;
- its `RECORD#<document-id>` item exists;
- CloudWatch has no worker failure;
- DLQs are clean;
- no raw customer document content appears in logs.
