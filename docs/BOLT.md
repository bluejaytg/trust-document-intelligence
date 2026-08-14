# Bolt / StackBlitz Launch

The repository is a Python/AWS monorepo with the React/Vite application under `apps/web`. A thin root `package.json` exists only so Bolt/StackBlitz can discover, install, and launch the frontend from the repository root without moving or duplicating the UI.

## Import or refresh from GitHub

Import `bluejaytg/trust-document-intelligence` into Bolt through its GitHub/StackBlitz integration. If the project was imported before the root launcher was added, sync or refresh it from the latest `main` rather than creating a second copy.

StackBlitz reads the root `package.json`, installs dependencies, and uses the configured `npm run dev` start command. The root `postinstall` delegates dependency installation to `apps/web`, and the root `dev` script starts Vite on `0.0.0.0` so the WebContainer preview can expose it.

## Manual launch

From the repository root:

```bash
npm ci
npm run dev
```

You should not need to `cd apps/web` to launch the frontend in Bolt anymore.

The root scripts intentionally delegate to the existing frontend:

```text
repo root package.json
        ↓
apps/web package.json
        ↓
Vite / React UI
```

The source frontend remains `apps/web`; the root package is only launch/developer tooling.

## Frontend environment

The frontend environment file still lives at:

```text
apps/web/.env
```

For the current working interactive demo, keep:

```text
VITE_API_BASE_URL=http://localhost:8000
VITE_API_KEY=trust-demo-local
VITE_UPLOAD_MODE=local
```

The API key must match the FastAPI demo key.

## Important hosting boundary

A successful Bolt preview or publish proves the frontend can build and run. The current public Bolt-hosted UI is not yet the full cloud demo because the FastAPI read path still needs the DynamoDB cloud-state adapter and the frontend AWS upload path still needs final response-error handling.

Do not switch `VITE_UPLOAD_MODE` to `aws` until the UI → AWS → DynamoDB → API → UI loop has been completed and smoke-tested.

## Troubleshooting

If a previously imported Bolt project still uses the old nested terminal command:

1. sync the project from GitHub `main`;
2. stop any manually started Vite process;
3. return to the repository root;
4. run `npm ci`;
5. run `npm run dev`;
6. open the detected preview/port when Bolt offers it.

Do not add a GitHub personal access token to the Bolt terminal just to launch this project; the repository should stay connected through Bolt/StackBlitz's GitHub integration.
