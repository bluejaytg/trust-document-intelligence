# Bolt / StackBlitz Launch

The source repository is a Python/AWS monorepo. The React/Vite application remains authoritative under `apps/web` on `main`.

Bolt should **not** use `main` as a two-way editing branch. A prior Bolt sync deleted frontend support files from the monorepo, so Bolt now gets a dedicated frontend-only branch:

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
npm run dev
```

Vite should be detected directly because `package.json`, `index.html`, and `src/` are at the repository root.

## Frontend environment

On `bolt-ui-mirror`, create `.env` beside `package.json` using `.env.example` as the template.

For the current interactive demo, keep:

```text
VITE_API_BASE_URL=http://localhost:8000
VITE_API_KEY=trust-demo-local
VITE_UPLOAD_MODE=local
```

The API key must match the FastAPI demo key.

## Important hosting boundary

A successful Bolt preview or publish proves the frontend can build and run. It is not yet the complete public cloud demo because the hosted UI still needs a publicly reachable FastAPI read path backed by DynamoDB cloud state.

Do not switch `VITE_UPLOAD_MODE` to `aws` until the UI -> AWS -> DynamoDB -> API -> UI loop has been completed and smoke-tested.

## Source-control rule

GitHub `main` is authoritative. Make product/frontend changes in normal feature branches against `main`, pass CI, and merge them there. The mirror workflow then updates `bolt-ui-mirror` automatically.

Do not manually copy Bolt-generated code back into `main`, and do not add a GitHub personal access token to the Bolt terminal just to launch or publish the UI.
