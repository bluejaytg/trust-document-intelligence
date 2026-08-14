# Bolt / StackBlitz Launch

The source repository is a Python/AWS monorepo. The React/Vite application remains authoritative under `apps/web` on `main`.

Bolt should **not** use `main` as a two-way editing branch. A prior Bolt sync deleted frontend support files from the monorepo, so Bolt uses the dedicated frontend-only branch:

```text
main
└── apps/web          <- source of truth
      │
      │ GitHub Action: Sync Bolt UI Mirror
      ▼
bolt-ui-mirror        <- Bolt/StackBlitz publishing branch
├── package.json
├── package-lock.json
├── index.html
├── src/
├── vite.config.ts
└── ...
```

## Bolt branch to use

Import `bluejaytg/trust-document-intelligence` through Bolt/StackBlitz's GitHub integration, then switch the project to:

```text
bolt-ui-mirror
```

Do not use `main` for the Bolt project. `main` contains the backend, infrastructure, tests, and the authoritative `apps/web` source.

The mirror branch is refreshed automatically whenever `apps/web/**` changes on `main`. The sync workflow uses `git subtree split` so the mirror branch contains the frontend at repository root without copying backend or infrastructure files into Bolt.

## Launch in Bolt

From the mirror branch root:

```bash
npm ci
npm run dev -- --host 0.0.0.0
```

If the preview is blank on a fresh import, create `.env` before restarting Vite. The frontend intentionally refuses to start without `VITE_API_BASE_URL`.

## Local preview before the cloud bridge is deployed

Use this only while the public API is not deployed:

```text
VITE_API_BASE_URL=http://localhost:8000
VITE_API_KEY=trust-demo-local
VITE_UPLOAD_MODE=local
```

A Bolt-hosted browser cannot call the FastAPI server on another computer's `localhost`. This configuration is useful only for validating the UI shell or when the frontend and API are running in the same local environment.

## Public AWS-backed configuration

The public API cloud bridge is implemented in the source repository, but it is not live until its change is merged and the AWS Terraform workflow is applied.

After the AWS apply succeeds, copy the Terraform output named:

```text
api_base_url
```

Then set the Bolt project `.env` beside `package.json` to:

```text
VITE_API_BASE_URL=https://<api-function-url>
VITE_API_KEY=<same DEMO_API_KEY configured in the GitHub dev Environment>
VITE_UPLOAD_MODE=aws
```

Restart Vite after changing `.env`:

```bash
npm run dev -- --host 0.0.0.0
```

The intended live path is:

```text
Bolt UI
  -> HTTPS FastAPI Lambda Function URL
  -> create/read batch in DynamoDB
  -> request presigned S3 upload URL
  -> browser PUT PDF to private SSE-KMS S3
  -> existing async Textract/Bedrock workers
  -> DynamoDB job + normalized record
  -> FastAPI cloud-state adapter
  -> Bolt UI polls and renders status, records, reconciliation, audit, and exports
```

In AWS mode the UI polls the cloud-state endpoints while processing is asynchronous. A newly uploaded file can briefly leave the batch in `created` before the S3 event creates the first worker job; this is expected.

## Demo access-key boundary

`VITE_API_KEY` is delivered to browser JavaScript and is therefore visible to a determined visitor. It is a **demo access gate**, not production user authentication or tenant identity.

For demos:

- use a dedicated random key;
- keep it separate from AWS credentials;
- rotate it when the demo window changes;
- never place AWS access keys or GitHub tokens in Bolt.

Production authentication should use a real identity layer rather than a client-visible shared key.

## Publish to Bolt Hosting

Once the AWS-backed preview passes the end-to-end smoke test, use Bolt's **Publish** button for the first live `*.bolt.host` deployment. Later frontend releases use **Update** after `bolt-ui-mirror` refreshes.

Do not publish the AWS-mode frontend until all of these work from the Bolt preview:

1. create a batch;
2. upload a synthetic PDF through the presigned S3 path;
3. see asynchronous processing status update;
4. see the normalized record;
5. open reconciliation;
6. open the audit trail;
7. download an export.

## Source-control rule

GitHub `main` is authoritative. Make product/frontend changes in normal feature branches against `main`, pass CI, and merge them there. The mirror workflow then updates `bolt-ui-mirror` automatically.

Do not manually copy Bolt-generated code back into `main`, and do not add a GitHub personal access token to the Bolt terminal just to launch or publish the UI.
