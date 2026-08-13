# T.R.U.S.T. Document Intelligence

Privacy-aware property operations document intelligence for batch PDF intake, sanitization, structured extraction, review, export, and download.

## Architecture

This repository contains:

- **Backend** (`services/api/`): FastAPI service (T.R.U.S.T. Document Intelligence API v0.3.0) handling document processing, normalization, security analysis, risk classification, tenant isolation, authoritative state, audit, and exports.
- **Frontend** (`apps/web/`): React + TypeScript + Vite web application providing the operational UI for the T.R.U.S.T. system.

The frontend is a client of T.R.U.S.T. — it handles presentation, user interaction, review, correction, upload, download, and visibility. The backend owns document processing, normalization, security analysis, risk classification, tenant isolation, authoritative state, audit, and exports.

## Frontend

### Location

The frontend application lives in `apps/web/`.

### Tech Stack

- React 18
- TypeScript
- Vite
- Tailwind CSS
- React Router
- TanStack Query (server-state management)
- Vitest + React Testing Library (tests)
- lucide-react (icons)

### Local Setup

1. Navigate to the frontend directory:
   ```bash
   cd apps/web
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Copy the environment file:
   ```bash
   cp .env.example .env
   ```

4. Edit `.env` to point to your backend:
   ```
   VITE_API_BASE_URL=http://localhost:8000
   VITE_API_KEY=
   VITE_UPLOAD_MODE=local
   ```

5. Start the dev server:
   ```bash
   npm run dev
   ```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|--------|
| `VITE_API_BASE_URL` | Base URL of the FastAPI backend. **Required.** | `http://localhost:8000` |
| `VITE_API_KEY` | Optional API key sent as `X-API-Key` header. | (empty) |
| `VITE_UPLOAD_MODE` | Upload mode: `local` (direct document upload) or `aws` (presigned S3 upload). | `local` |

### Running the Backend

The frontend requires the FastAPI backend to be running. From the repository root:

```bash
python -m pip install -e '.[dev,aws]'
uvicorn services.api.app.main:app --reload --port 8000
```

### Running the Frontend

```bash
cd apps/web
npm install
npm run dev
```

The frontend will be available at `http://localhost:5173`.

### Frontend Scripts

| Script | Description |
|--------|------------|
| `npm run dev` | Start the Vite dev server |
| `npm run build` | Production build |
| `npm run lint` | Run ESLint |
| `npm run typecheck` | TypeScript type checking |
| `npm test` | Run tests (Vitest) |
| `npm run test:watch` | Run tests in watch mode |

### Upload Modes

#### Local Mode (Default)

Documents are uploaded directly to the backend via `POST /v1/batches/{batch_id}/documents` using `multipart/form-data`. This is the default mode and works without any AWS configuration.

#### AWS Mode (Future)

When `VITE_UPLOAD_MODE=aws` is set, the frontend uses the presigned URL upload flow:
1. Request an upload intent from `POST /v1/batches/{batch_id}/uploads`
2. PUT the PDF directly to the returned S3 presigned URL
3. Include the returned `required_headers`
4. Backend processes the document asynchronously

AWS mode requires the backend to have AWS processing enabled and storage configured. **AWS deployment is intentionally deferred** — the frontend architecture supports it but defaults to local mode.

### API Integration Design

The frontend uses a centralized API client (`src/api/client.ts`) that:
- Reads `VITE_API_BASE_URL` from environment
- Sends `X-API-Key` header if `VITE_API_KEY` is configured
- Never sends `tenant_id` — the backend derives tenant identity from the authenticated principal
- Handles HTTP errors (400, 401, 404, 422, 500, 503) with user-friendly messages
- Uses TanStack Query for server-state caching, polling, and invalidation

The upload service (`src/services/uploadService.ts`) provides an abstraction that can switch between `local` and `aws` modes via `VITE_UPLOAD_MODE` without redesigning the application.

### Backend Connection Status

The top bar displays a connection indicator that polls the backend health endpoint (`/health`) every 30 seconds. It shows "Backend Connected" or "Backend Unavailable" without continuously hammering the server.

### Privacy and Security

- Extracted document descriptions and content are treated as untrusted text — the UI never uses `dangerouslySetInnerHTML`
- Risk hard-stop candidates are visually prominent with red borders and clear warning language
- Security flags (prompt injection, prohibited safety language) surface amber warnings
- The UI does not implement authorization rules — T.R.U.S.T. authorization belongs to backend deterministic services

## AWS Boundary

AWS deployment is **intentionally deferred**. This frontend feature does not provision:
- S3, Lambda, Textract, Comprehend, Bedrock, SQS, SNS, DynamoDB, IAM, API Gateway, CloudFront, or Cognito

The frontend contains the AWS upload adapter but defaults to `VITE_UPLOAD_MODE=local`. AWS configuration will be done separately.

## CI

The GitHub Actions workflow runs three jobs:

1. **Python** (3.11, 3.12): Lint + test the backend
2. **Terraform Static**: Format check + validate infrastructure
3. **Frontend**: Lint + typecheck + test + build the web application

## Backend

See `services/api/` for the FastAPI backend. The backend remains the system of record for all document processing, normalization, and authoritative state.
