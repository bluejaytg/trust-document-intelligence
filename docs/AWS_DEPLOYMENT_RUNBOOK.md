# AWS Document Processing Deployment Runbook

This runbook deploys the asynchronous Document Intelligence processing path to AWS. It does **not** deploy T.R.U.S.T. authorization, spend approval, vendor dispatch, invoice approval, or PMS execution.

## 1. Deployment boundary

The AWS path is:

```text
PDF upload
  -> private SSE-KMS S3
  -> intake SQS
  -> intake Lambda
  -> Textract async analysis
  -> SNS completion topic
  -> completion SQS
  -> completion Lambda
  -> Comprehend PII sanitization when required
  -> Bedrock structured extraction
  -> DynamoDB job + normalized record state
```

Zero Trust controls already represented in the infrastructure include GitHub OIDC instead of static AWS keys, separate runtime roles, private S3 with Block Public Access, TLS-only bucket policy, KMS encryption, tenant-scoped object keys, SQS DLQs, DynamoDB encryption/PITR/TTL, and Bedrock invocation restricted to configured resource ARNs.

Start with `dev`. Do not deploy production first.

## 2. Values to collect before touching AWS

Record these values in your deployment notes:

- AWS account ID.
- AWS region. Default in the repo is `us-east-1`.
- Bedrock model or inference profile ID used for structured extraction.
- Comma-separated **exact** Bedrock inference profile/model ARNs that the completion Lambda may invoke.
- Whether the GitHub Actions OIDC provider already exists in the AWS account.

Use a synthetic PDF only for the first smoke test. Do not use resident PII or a real customer document.

## 3. One-time GitHub OIDC + Terraform state bootstrap

The bootstrap template is `infra/bootstrap/github-oidc.yaml`.

First confirm the AWS identity you are operating as:

```bash
aws sts get-caller-identity
```

If this AWS account does **not** already have the GitHub Actions OIDC provider, deploy with:

```bash
aws cloudformation deploy \
  --stack-name trust-document-intelligence-bootstrap \
  --template-file infra/bootstrap/github-oidc.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides \
    GitHubOwner=bluejaytg \
    GitHubRepository=trust-document-intelligence \
    CreateGitHubOidcProvider=true
```

If `token.actions.githubusercontent.com` is already registered as an IAM OIDC provider in the account, use:

```text
CreateGitHubOidcProvider=false
```

Do not create a duplicate provider.

Capture the bootstrap outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name trust-document-intelligence-bootstrap \
  --query 'Stacks[0].Outputs[].[OutputKey,OutputValue]' \
  --output table
```

Required outputs:

- `GitHubDeployRoleArn`
- `TerraformStateBucketName`

The bootstrap state bucket is versioned and retained if the bootstrap stack is removed. Do not manually delete it during normal rollback.

## 4. Configure GitHub deployment variables

For the `dev` GitHub Environment, configure:

| Variable | Value |
| --- | --- |
| `AWS_DEPLOY_ROLE_ARN` | `GitHubDeployRoleArn` from the bootstrap stack |
| `TF_STATE_BUCKET` | `TerraformStateBucketName` from the bootstrap stack |
| `AWS_REGION` | Deployment region, normally `us-east-1` |

Do **not** add `AWS_ACCESS_KEY_ID` or `AWS_SECRET_ACCESS_KEY`. The deploy workflow exchanges the GitHub OIDC token for a short-lived AWS role session.

The bootstrap trust policy permits deployment from `main` and branches matching `feature/aws-*`.

## 5. Confirm Bedrock access before Terraform apply

In the selected region, verify that the AWS account has access to the chosen Bedrock model/inference profile.

Record:

```text
bedrock_model_id=<model-or-inference-profile-id>
bedrock_invoke_resources_csv=<exact-arn-1>,<exact-arn-2>,...
```

For cross-region inference, include the inference profile ARN and every destination foundation-model ARN required by that profile. Do not replace the list with `*` merely to get a test working.

## 6. Run Terraform plan from GitHub Actions

Open **Actions -> AWS Document Processing Deploy -> Run workflow**.

Use:

```text
command: plan
environment: dev
bedrock_model_id: <chosen model/profile>
bedrock_invoke_resources_csv: <exact allowed ARNs>
```

The workflow will:

1. Build the Python 3.14 Lambda package.
2. Verify both Lambda handlers import from the packaged runtime.
3. Assume `AWS_DEPLOY_ROLE_ARN` through GitHub OIDC.
4. Initialize the remote Terraform backend in `TF_STATE_BUCKET`.
5. Validate Terraform.
6. Generate a saved Terraform plan.

Inspect the plan before applying. A first `dev` plan should create the resource groups listed below; it should not propose unrelated resources in the AWS account.

## 7. Expected AWS resources

Names are prefixed with:

```text
trust-document-intelligence-dev
```

Expected resources include:

- One private S3 document bucket with a unique account/region suffix.
- One customer-managed KMS key and alias for document/state encryption.
- DynamoDB state table with `pk`/`sk`, `gsi1`, PITR, KMS encryption, and TTL.
- Intake SQS queue and intake DLQ.
- Completion SQS queue and completion DLQ.
- Textract SNS completion topic and SQS subscription.
- S3 notification from `tenants/**/*.pdf` uploads to the intake queue.
- Intake Lambda and CloudWatch log group.
- Completion Lambda and CloudWatch log group.
- SQS event-source mapping for each Lambda.
- Textract publish IAM role.
- Intake Lambda IAM role/policy.
- Completion Lambda IAM role/policy.

Default operating limits in Terraform are intentionally conservative:

- Intake Lambda: 512 MB, 120-second timeout, reserved concurrency 5.
- Completion Lambda: 1024 MB, 900-second timeout, reserved concurrency 5.
- Raw source-document retention: 7 days.
- DynamoDB state TTL: 14 days.
- Maximum document size: 10 MB.
- Comprehend PII score threshold: 0.80.

## 8. Apply only after the plan is reviewed

Run the same workflow again with the exact same model/resource inputs and:

```text
command: apply
environment: dev
```

The workflow applies the saved plan generated during that run. Deployment concurrency is serialized per environment so two applies should not overlap.

After apply, capture Terraform outputs:

```bash
terraform -chdir=infra/terraform output
```

Expected outputs:

- `document_bucket`
- `document_kms_key_arn`
- `state_table`
- `intake_queue_url`
- `completion_queue_url`
- `textract_topic_arn`
- `intake_lambda_arn`
- `completion_lambda_arn`

## 9. First AWS smoke test

### Important current integration boundary

The AWS workers persist asynchronous document jobs and normalized records in DynamoDB. The current FastAPI batch/document/record views still use the local in-memory repository.

Therefore, the first AWS smoke test validates the **AWS processing pipeline itself** through S3, SQS, Lambda, Textract, CloudWatch, and DynamoDB. Do not interpret a missing cloud-generated record in the current UI as an AWS worker failure.

Do **not** switch the frontend to `VITE_UPLOAD_MODE=aws` until the API has a DynamoDB-backed/read-through cloud-state adapter and the frontend AWS PUT path has explicit upload-response error handling.

### Direct synthetic upload

Generate two UUIDs locally:

```bash
BATCH_ID=$(python -c 'import uuid; print(uuid.uuid4())')
DOCUMENT_ID=$(python -c 'import uuid; print(uuid.uuid4())')
TENANT_ID=smoke-tenant
```

Set the Terraform outputs in your shell:

```bash
DOCUMENT_BUCKET=<document_bucket>
DOCUMENT_KMS_KEY_ARN=<document_kms_key_arn>
STATE_TABLE=<state_table>
```

Use a synthetic PDF named `smoke-test.pdf`, then upload it using the same object-key contract as the application:

```bash
OBJECT_KEY="tenants/${TENANT_ID}/batches/${BATCH_ID}/documents/${DOCUMENT_ID}/smoke-test.pdf"

aws s3api put-object \
  --bucket "$DOCUMENT_BUCKET" \
  --key "$OBJECT_KEY" \
  --body smoke-test.pdf \
  --content-type application/pdf \
  --server-side-encryption aws:kms \
  --ssekms-key-id "$DOCUMENT_KMS_KEY_ARN" \
  --metadata privacy-mode=sanitized
```

Then verify the path in this order:

1. S3 object exists and reports SSE-KMS.
2. Intake queue drains normally.
3. Intake Lambda logs show the event was accepted without raw PDF text in logs.
4. A Textract asynchronous job is started.
5. SNS publishes completion metadata to the completion queue.
6. Completion Lambda processes the message.
7. DynamoDB document job reaches `completed` or `review_required`.
8. DynamoDB contains the normalized record item.
9. Both DLQs remain empty.

Document job key format:

```text
pk = TENANT#<tenant-id>
sk = DOC#<document-id>
```

Normalized record key format:

```text
pk = TENANT#<tenant-id>
sk = RECORD#<document-id>
```

Inspect the job:

```bash
aws dynamodb get-item \
  --table-name "$STATE_TABLE" \
  --key "{\"pk\":{\"S\":\"TENANT#${TENANT_ID}\"},\"sk\":{\"S\":\"DOC#${DOCUMENT_ID}\"}}" \
  --consistent-read
```

Inspect the normalized record:

```bash
aws dynamodb get-item \
  --table-name "$STATE_TABLE" \
  --key "{\"pk\":{\"S\":\"TENANT#${TENANT_ID}\"},\"sk\":{\"S\":\"RECORD#${DOCUMENT_ID}\"}}" \
  --consistent-read
```

Check Lambda logs without dumping document payloads:

```bash
aws logs tail /aws/lambda/trust-document-intelligence-dev-intake --since 10m
aws logs tail /aws/lambda/trust-document-intelligence-dev-completion --since 10m
```

Check DLQ depth using each DLQ URL from the AWS console or CLI:

```bash
aws sqs get-queue-attributes \
  --queue-url <dlq-url> \
  --attribute-names ApproximateNumberOfMessages
```

Expected value after a successful smoke test is `0` for both DLQs.

## 10. Backend environment values after AWS verification

When the API cloud-state bridge is ready, map deployment outputs/settings to the backend environment:

```text
AWS_PROCESSING_ENABLED=true
AWS_REGION=<region>
DOCUMENT_BUCKET=<document_bucket>
DOCUMENT_KMS_KEY_ARN=<document_kms_key_arn>
STATE_TABLE=<state_table>
INTAKE_QUEUE_URL=<intake_queue_url>
TEXTRACT_COMPLETION_QUEUE_URL=<completion_queue_url>
TEXTRACT_SNS_TOPIC_ARN=<textract_topic_arn>
BEDROCK_MODEL_ID=<bedrock_model_id>
```

The Lambda runtime receives its own processing configuration from Terraform. Do not copy AWS credentials into application environment variables.

## 11. Rollback and emergency stop

### Failed plan

Do nothing in AWS. Correct the configuration/code and generate a new plan.

### Failed apply

1. Save the failed workflow logs and Terraform error.
2. Run a fresh `plan` before changing anything manually.
3. Do not delete the Terraform state bucket.
4. Do not manually delete resources that Terraform still owns unless recovery requires it and the state is reconciled afterward.

### Runaway processing or repeated failures

Use the least destructive stop first:

1. Disable the SQS event-source mapping or temporarily set the affected Lambda reserved concurrency to `0`.
2. Preserve messages in the queue/DLQ for diagnosis.
3. Inspect CloudWatch logs using document IDs/job IDs, not raw document text.
4. Correct the cause and restore Terraform-managed settings.

### Roll back application code

Redeploy a known-good repository commit through the same GitHub OIDC/Terraform workflow. Avoid hand-uploading Lambda ZIPs because that creates drift from Terraform.

### Roll back disposable `dev` infrastructure

Use `terraform destroy` only when intentionally removing the whole `dev` environment and only after reviewing the destroy plan. KMS deletion is delayed by the configured 30-day window. The separate bootstrap state bucket is retained by CloudFormation and should normally remain intact.

DynamoDB point-in-time recovery and the versioned Terraform state bucket are recovery controls; they are not substitutes for reviewing the plan before apply.

## 12. Deployment exit criteria

Do not call the AWS milestone complete until all of these are true:

- GitHub deployment uses OIDC; no long-lived AWS keys are stored in GitHub.
- Terraform plan contains only intended Document Intelligence resources.
- Terraform apply completes successfully.
- Synthetic PDF reaches `completed` or `review_required` in DynamoDB.
- A normalized DynamoDB record exists for the synthetic document.
- Intake and completion DLQs are empty.
- CloudWatch logs do not contain raw document content.
- KMS encryption and S3 Block Public Access are confirmed.
- Bedrock IAM resources are exact ARNs, not wildcarded for convenience.
- The UI remains in local upload mode until the cloud-state API bridge and upload-response handling are verified.

At that point the AWS processing plane is proven independently and can be connected to the UI/API without changing the T.R.U.S.T. authorization boundary.
