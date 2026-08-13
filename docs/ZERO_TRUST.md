# Zero Trust Design Notes

This service treats every request, document, identity assertion, and downstream integration as untrusted until explicitly validated.

## Implemented in the document-processing feature

- **Deny by default:** all batch/document/record/export APIs require authentication; only `/health` is public.
- **Tenant identity is server-derived:** callers cannot submit a `tenant_id` to select an authorization scope.
- **Constant-time demo credential comparison:** the local API-key boundary avoids naive string comparison. Production will replace the demo key with OIDC/Cognito/JWT verification.
- **Tenant-scoped reads:** knowing a UUID is insufficient to read a batch or record owned by another tenant.
- **Strict upload validation:** sanitized filenames, PDF extension, PDF magic bytes, file-size limit, per-document page limit, and per-batch limits.
- **No implicit document trust:** document content is data only. Prompt-injection-like instructions are flagged and cannot change application policy.
- **Privacy before generative extraction:** sanitized/maximum modes redact configured sensitive fields before the extraction adapter. Bedrock is not yet connected.
- **No invented system-of-record IDs:** extracted labels remain labels until AppFolio/Yardi resolution.
- **No authorization in the parser:** risk candidates are observations only. Spend/hard-stop/dispatch decisions remain in T.R.U.S.T.
- **Minimal audit metadata:** audit events never contain raw PDF text; events use a SHA-256 chain to make local tampering detectable.
- **Human correction path:** review records can be corrected explicitly; extraction confidence is never treated as authorization.
- **Dependency isolation:** S3, Textract, Comprehend, Bedrock, storage, and T.R.U.S.T. remain replaceable ports/adapters.

## Production controls for the AWS milestone

- GitHub OIDC rather than long-lived deployment keys.
- Separate deployment and runtime IAM roles.
- S3 Block Public Access, SSE-KMS, scoped object prefixes, short-lived presigned uploads.
- DynamoDB conditional writes for batch quotas/idempotency and tenant partitioning.
- SQS + DLQ with least-privilege send/receive policies.
- Lambda/container runtime with no public ingress except the explicit API boundary.
- CloudWatch structured security/audit logs with document content excluded.
- Secrets Manager for integration secrets.
- WAF/rate limiting at the public edge.
- Service-to-service authentication and request correlation.
- Retention/deletion policy for source PDFs and generated exports.
- Bedrock guardrails/structured-output validation as defense in depth, never as the authorization layer.
