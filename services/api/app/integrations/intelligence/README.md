# Intelligence Provider Gateway — Parked Feature

**Status:** scaffold only; intentionally **not wired into the runtime**.

This directory preserves the design for a future model/provider-agnostic intelligence layer without changing the working T.R.U.S.T. Document Intelligence demo.

## Principle

> Providers are replaceable. Contracts, events, validation, and T.R.U.S.T. governance stay stable.

The current deployed implementation constructs `AwsBedrockExtractor` directly in `services/aws_runtime/dependencies.py`. The document processor itself already depends only on an object that exposes:

```python
extract(text: str, document_type: str) -> structured extraction
```

That is the seam for this gateway.

## Target flow

```text
PDF upload
  -> S3 event
  -> SQS intake
  -> Textract
  -> completion event
  -> Intelligence Provider Gateway
       -> Bedrock provider (current/default)
       -> Qwen/local provider (future)
       -> other provider (future)
  -> same validated extraction contract
  -> same normalization
  -> same AP enrichment
  -> same deterministic reconciliation/review rules
  -> same DynamoDB state
  -> same API/UI
```

Changing the model provider must not change the downstream business events or T.R.U.S.T. decision logic.

## Scaffold files

- `base.py` — provider protocol and current extraction-result alias.
- `bedrock.py` — thin adapter around the existing `AwsBedrockExtractor`.
- `qwen.py` — explicit placeholder for a future OpenAI-compatible local/Qwen endpoint.
- `router.py` — provider-name/configuration vocabulary; not connected to runtime yet.

## Implementation plan when demand justifies it

1. Add provider contract tests using the existing Bedrock extraction schema as the compatibility baseline.
2. Keep `bedrock` as the default provider so behavior remains unchanged when no new configuration is supplied.
3. Wire `services/aws_runtime/dependencies.py` through a provider factory/router instead of constructing `AwsBedrockExtractor` directly.
4. Add `INTELLIGENCE_PROVIDER=bedrock` configuration with fail-closed validation for unknown providers.
5. Run the full Python/Frontend/Terraform CI suite and compare representative normalized records before/after the refactor.
6. Deploy the refactor with Bedrock still selected and repeat the existing AWS smoke test before enabling any new provider.
7. Implement `QwenIntelligenceProvider` against an OpenAI-compatible endpoint such as vLLM or another approved local inference server.
8. Require Qwen/local output to validate against the same application schema before normalization; do not let provider-specific output leak into T.R.U.S.T. business rules.
9. Add timeout, retry, error-classification, telemetry, and provider-identification metadata without logging sensitive document text.
10. Only then decide where Qwen runs: customer hardware, a private local server, or cloud GPU infrastructure.

## Non-goals for the parked scaffold

- no automatic model selection;
- no LLM-selected routing;
- no fallback between providers without an explicit policy;
- no new AWS resources;
- no new GPU infrastructure;
- no change to Textract, SQS, SNS, DynamoDB, reconciliation, review routing, exports, or the UI;
- no claim that the current production/demo runtime is fully model-agnostic today.

## Commercial language

Safe current positioning:

> T.R.U.S.T. is designed so the intelligence provider can evolve based on privacy, cost, and performance requirements. The current implementation uses AWS Bedrock, while the governed workflow and deterministic business controls remain separate from the model layer.

Avoid claiming that arbitrary providers can already be swapped in production until this branch is completed, merged, deployed, and smoke-tested.
