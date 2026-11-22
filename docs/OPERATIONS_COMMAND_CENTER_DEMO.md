# T.R.U.S.T. Operations Command Center — Fictional Interactive Demo

## Purpose
Demonstrate how a phone-first property-management office can record resident maintenance
calls, plan worker assignments, verify resident access, track job progress and view
move-in readiness while the owner steps back from routine dispatch.

This is a **frontend-only scenario**, not a live maintenance system. The demonstration
does not call an operational dispatch backend, AppFolio, GPS, telephony or a payment API.
Do not enter real resident, worker or company data into the simulated operations forms.

## What has been added
- `/operations` — owner command center with large-screen mode, exception indicators,
  work orders, move-ins and a link back to the existing document processing flow
- `/operations/dispatch` — skill-filtered worker suggestions, manual assignment,
  worker phone confirmation, resident access, job progress and office closeout
- `/operations/maintenance` — leasing-agent phone intake and structured availability
- `/operations/workers` — worker skills, availability and contact preference
- `/operations/move-ins` — repairs, paperwork and inspection readiness checks

All records are synthetic and stored in browser memory, not DynamoDB. Resetting the
demo or reloading the page resets the operational state. Existing document-processing
pages, AWS pipeline, exports and FastAPI routes are deliberately unchanged.

## Suggested 12-minute walkthrough
1. Open `/operations` and use big-screen mode for the owner's view.
2. Select Friday backlog: explain how phone calls are captured and outstanding work is visible.
3. Select Sunday planning: review available HVAC, painting and plumbing workers.
4. Select Monday 7 AM: open Dispatch, confirm O2 House resident access and mark the
   HVAC worker contacted by phone. Start the job, based on human confirmation.
5. Open Maintenance Intake and add a new fictional plumbing request. Return to
   Dispatch, select a qualified worker and record the assignment.
6. Add an electrical hazard: show that the simulated rules block dispatch and require
   human safety triage; the demo must not imply an actual emergency-response service.
7. Select 11 AM–noon: show new jobs, open follow-ups and the phone-first update process.
8. Mark a worker's job reported complete, then separately verify it from the office.
9. Review move-in readiness and remaining checks.
10. Select "Go to document processing" and use pre-approved **synthetic** PDF fixtures
    to demonstrate the existing AWS invoice extraction/reconciliation flow.

## Rule boundary
`apps/web/src/lib/operationsDemo.ts` contains **illustrative deterministic rules**
only. It filters worker candidates by trade skill and stated availability, sorts by
open workload and blocks selected safety indicators. It does not assign workers
automatically, send notifications, authorize expenditures or execute external writes.

For a pilot, all authoritative safety, skills, availability, approval and dispatch
rules must be implemented and tested **server-side** behind authenticated FastAPI
operations APIs. Do not reuse client-side demo logic as production authorization.

## Run locally
```bash
cd apps/web
npm ci
npm run lint
npm run typecheck
npm test
npm run build
npm run dev
```

## GitHub and Bolt integration
`main` is the engineering source of truth. The existing
`.github/workflows/sync-bolt-ui-mirror.yml` rebuilds the frontend-only
`bolt-ui-mirror` on pushes to `main` affecting `apps/web/**`.
The mirror is force-updated and **must not contain independent source changes**.
Review this feature branch via a pull request, then merge only after checks and
confirmation of Bolt's actual linked branch.

## Out of scope
Live AppFolio writes, automatic worker dispatch, GPS tracking, telephone automation,
Section 8 eligibility decisions, financial approvals, Quicken synchronization and
payment execution. Each requires separate requirements, authentication and testing.


## Phase 2: Engine API adapter is staged, not enabled in Bolt

A companion draft PR in `bluejaytg/trust-engine-monorepo` defines the
persistent **development-only** phone-first dispatch API. The frontend now
includes `apps/web/src/api/operations.ts`, with typed methods matching
that API for reading the board, creating a request, confirming access,
confirming worker availability, suggesting workers, recording an assignment,
and recording worker phone confirmation.

**The hosted Bolt UI still uses synthetic, browser-only operations data.**
The adapter is not invoked by the current demonstration screens; no
tenant records, API keys or maintenance data are synchronized to Bolt.

For local isolated developer testing, use a local Vite frontend and local
FastAPI instance, with `VITE_OPERATIONS_API_BASE_URL=http://localhost:8000`.
The adapter refuses non-local browser origins and is not a production
gateway. The backend rejects dispatch calls unless explicitly enabled
outside production.

Do not connect the hosted frontend until T.R.U.S.T. Engine has an
authenticated server-side gateway that derives tenant/actor identity,
enforces roles, and exposes a supported /v1/dispatch contract.
Keep demo and connected modes visibly distinct.


## Phase 3: Authenticated operations gateway contract (awaiting identity provider)

The companion Engine draft PR introduces a **role-scoped OIDC gateway**:
`/v1/operations`. The React side now has
`apps/web/src/api/operationsGateway.ts`, a typed HTTPS client that obtains
a short-lived Bearer access token **at request time** via an injected
`getAccessToken` function.

This client deliberately does **not** store access tokens, create JWTs,
hardcode client secrets, or trust caller-provided tenant headers. It handles
401, 403 and 503 as failures, not as permission to silently fall back to
fictional results. Security and data separation tests are in
`apps/web/src/test/operations-gateway.test.ts`.

**Not yet operational:** No identity provider, OAuth client registration,
login interface, API domain or deployed tenant gateway is configured. The
existing Bolt app still runs only the synthetic Operations demo, and the
Document Intelligence AWS functionality is unchanged. Do not describe
the frontend as currently connected to live persistent operations records.

To enable connected operations later, choose the identity provider
(Microsoft Entra ID or AWS Cognito, for example), register an API audience
and role claims, restrict allowed origins, implement the chosen provider's
authorization-code/PKCE login, and inject a memory-held access-token provider.
Then integrate the gateway client into the operations screens behind
an explicit authenticated/fictional environment switch.

The owner should first preview the current synthetic dashboard in Bolt
before the first merge or any real-property data is considered.
