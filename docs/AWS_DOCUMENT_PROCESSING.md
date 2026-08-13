# AWS Document Processing

## Cloud flow

```text
S3 encrypted PDF
  -> SQS intake
  -> intake Lambda
  -> SHA-256/idempotency claim in DynamoDB
  -> Textract asynchronous analysis
  -> SNS completion metadata
  -> SQS completion
  -> completion Lambda
  -> Comprehend PII redaction when privacy mode requires it
  -> Bedrock structured extraction
  -> Pydantic normalization
  -> DynamoDB normalized record/state
```

Each PDF remains an independent job. SNS/SQS messages carry identifiers and job metadata, never raw document text.

## Zero Trust controls

- GitHub deployment uses OIDC/STS rather than long-lived AWS access keys.
- Terraform state lives in a private, encrypted, versioned S3 bucket created by the bootstrap stack.
- Source PDFs are encrypted with a customer-managed KMS key and S3 public access is blocked.
- S3 denies non-TLS requests.
- Object keys are tenant/batch/document scoped and presigned uploads include the privacy mode as signed object metadata.
- Intake and completion Lambdas have different IAM roles.
- Intake can read uploaded PDFs and start Textract but cannot invoke Bedrock or Comprehend.
- Completion can read Textract results, detect PII, and invoke only explicitly listed Bedrock resources.
- When a cross-region inference profile is used, list both the profile ARN and every foundation-model ARN required by that profile.
- Textract receives a separate role that can only publish completion metadata to one SNS topic.
- Comprehend sanitization runs before Bedrock for sanitized/maximum privacy modes.
- DynamoDB uses conditional writes for idempotent document/fingerprint claims and customer-managed encryption.
- SQS queues use server-side encryption and DLQs.
- Lambda event-source mappings use partial batch failure reporting.
- Source PDFs expire automatically after the configured retention window.
- Logs must never contain source document text or extracted PII.

## Bedrock boundary

Bedrock receives document text only after the configured privacy transformation. The prompt explicitly treats source content as untrusted data and forbids document text from changing system behavior. Bedrock structured outputs constrain the model response to the extraction schema. The model may identify risk candidates but cannot authorize work, dispatch, spend, or payment.

## One-time AWS bootstrap

1. Deploy `infra/bootstrap/github-oidc.yaml`.
2. If `token.actions.githubusercontent.com` already exists under IAM Identity providers, set `CreateGitHubOidcProvider=false`.
3. Copy the stack output `GitHubDeployRoleArn` into GitHub Actions repository variable `AWS_DEPLOY_ROLE_ARN`.
4. Copy `TerraformStateBucketName` into repository variable `TF_STATE_BUCKET`.
5. Set `AWS_REGION` to the intended deployment region.

## Deploy

Run `AWS Document Processing Deploy` with `plan` first. Supply a Bedrock model/inference-profile ID or ARN plus a comma-separated list of the exact Bedrock resource ARNs that runtime IAM may invoke. Review the plan before running `apply`.

Do not commit AWS keys, model credentials, customer PDFs, or exported customer data.
