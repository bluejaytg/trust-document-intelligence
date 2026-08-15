# Intelligence Provider Gateway Roadmap

Branch: `feature/intelligence-provider-gateway`

Status: **parked / not production-wired**

## Why this exists

T.R.U.S.T. Document Intelligence currently uses AWS Bedrock for structured generative extraction. The surrounding event-driven workflow and deterministic business logic do not fundamentally require Bedrock specifically.

This parked feature preserves the architectural direction inspired by the Neutral Gateway pattern:

> Keep the business contract stable while allowing the execution engine behind the contract to change.

The goal is not to add providers for their own sake. The goal is to avoid coupling T.R.U.S.T. governance to whichever model/provider is commercially appropriate at a given time.

## When to revisit this branch

Resume implementation when at least one of these becomes real customer demand:

- a client requires documents to stay inside its own environment;
- a client requires a specific cloud/provider such as Azure;
- Bedrock cost or latency materially hurts a paid workflow;
- a customer needs offline/private inference;
- a local/open-weight model materially improves the target document workflow;
- BlueJay needs provider redundancy for a production SLA.

Do **not** finish this feature merely because a new model is interesting.

## Stable architecture boundary

These pieces should remain unchanged across intelligence providers:

```text
Browser / API
  -> presigned document upload
  -> S3 event
  -> SQS intake
  -> Textract / text extraction
  -> completion event
  -> privacy transformation
  -> Intelligence Provider Gateway
  -> validated structured extraction
  -> normalization
  -> AP transaction enrichment
  -> deterministic reconciliation
  -> deterministic review routing
  -> DynamoDB state
  -> API/UI/export
```

A provider is allowed to produce facts. It is not allowed to own:

- spend authorization;
- review policy;
- reconciliation policy;
- payment approval;
- vendor dispatch;
- T.R.U.S.T. execution decisions.

## Current implementation seam

Today `services/aws_runtime/dependencies.py` constructs `AwsBedrockExtractor` directly and passes it into `AwsDocumentProcessor` as `extractor`.

`AwsDocumentProcessor` only calls:

```python
self.extractor.extract(text=combined, document_type=document_type.value)
```

That dependency injection point is where the future router should be connected.

## Phase 1 — behavior-preserving gateway refactor

Objective: introduce the abstraction while keeping Bedrock as the only real provider and preserving the live demo behavior.

1. Add provider contract tests.
2. Keep the current validated extraction model as the compatibility contract.
3. Add `INTELLIGENCE_PROVIDER`, defaulting to `bedrock`.
4. Move provider construction behind a factory/router.
5. Make `BedrockIntelligenceProvider` delegate to the existing `AwsBedrockExtractor`.
6. Change only `services/aws_runtime/dependencies.py` to request a provider from the router.
7. Run full CI.
8. Compare synthetic normalized records and reconciliation results before/after refactor.
9. Deploy with `bedrock` still selected.
10. Repeat the AWS smoke test and live Bolt flow.

No new infrastructure should be needed for Phase 1.

## Phase 2 — Qwen/local provider

Objective: support a second provider without changing downstream contracts.

Recommended initial transport: an approved OpenAI-compatible inference endpoint, for example a vLLM deployment.

Implementation requirements:

- endpoint/base URL configuration;
- model identifier configuration;
- authentication configuration when remote;
- deterministic temperature/default inference settings appropriate to extraction;
- the same untrusted-document prompt boundary;
- schema-constrained or schema-validated response handling;
- strict Pydantic validation before returning provider output;
- no raw-document logging;
- bounded timeouts;
- retry policy that does not duplicate downstream processing;
- safe error classification;
- provider/model metadata for observability.

Possible hosting later:

```text
customer GPU / private server
        OR
BlueJay-controlled local server
        OR
cloud GPU instance
        -> vLLM / approved inference server
        -> Qwen/open-weight model
```

GPU/cloud infrastructure is only required when a real Qwen/local deployment is enabled.

## Phase 3 — additional providers

Only add adapters that are justified by a customer or operational requirement. Possible examples:

- Azure OpenAI;
- OpenAI API;
- another Bedrock-hosted model;
- another private OpenAI-compatible model server.

Each adapter must satisfy the same extraction contract.

## Routing policy

Version 1 should be explicit and deterministic:

```text
INTELLIGENCE_PROVIDER=bedrock
```

or later:

```text
INTELLIGENCE_PROVIDER=qwen
```

Do not let an LLM choose its own provider. Do not introduce dynamic fallback until there is an explicit policy for cost, privacy, failure modes, auditability, and retries.

## Security / governance requirements

Provider abstraction must not weaken existing controls:

- privacy processing occurs before generative extraction when required;
- document text remains untrusted data;
- provider output is schema-validated;
- unknown values remain unknown;
- provider output does not authorize actions;
- deterministic reconciliation and review routing remain downstream;
- secrets never enter frontend code;
- raw document text is excluded from application logs;
- provider/model identity is auditable without exposing sensitive content.

## Definition of done for future merge

Do not merge the completed gateway to `main` until all are true:

- Bedrock behavior remains backward compatible;
- default configuration still selects Bedrock;
- unit/provider contract tests pass;
- Python 3.11 and 3.12 CI pass;
- frontend and Terraform CI remain green;
- no new provider is silently selected;
- the existing AWS deployment can still be applied safely;
- post-deploy synthetic smoke test passes;
- live Bolt batch creation/upload/processing/reconciliation/export still passes.

## Current commercial positioning

Accurate language before this feature is completed:

> T.R.U.S.T. is designed so the intelligence provider can evolve based on privacy, cost, and performance requirements. The current implementation uses AWS Bedrock, while the governed workflow and deterministic controls remain separate from the model layer.

After multiple providers are fully implemented and deployed, the stronger `model/provider-agnostic` claim can be used without qualification.
