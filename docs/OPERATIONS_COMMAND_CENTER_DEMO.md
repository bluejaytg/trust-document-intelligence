# T.R.U.S.T. Operations — Nine-Worker Morning Briefing Demo

## Problem to demonstrate

The property owner described the **actual daily routine**: 7–8 AM preplanning
for nine maintenance workers, 8–9:30 AM phone calls about yesterday's work and
today's assignments, then flexible afternoon site visits and strategic property
sale planning.

The demo is intended to show that an office dispatcher can handle the **same
nine-person coordination process** without relying on the owner's private
notebooks. The owner can monitor progress from home.

## Demo flow (5–7 minutes)

1. Open `/operations`, select **Owner**. Show crew calls `0/9`,
   open repairs and blockers in the overview.
2. Switch to **Dispatcher**. The new **Morning Crew** screen is the
   default. Show all **nine** fictional workers, trade skills, check-in
   status and blockers in one list.
3. Select a worker. Capture **Yesterday**, **Today**, and **Blockers**.
   Click **Record call completed**. The progress bar changes to `1/9`,
   then the next pending worker is selected.
4. Demonstrate a second call or edit a previously checked-in worker;
   changes reopen that check-in until reconfirmed. A worker can be marked
   unavailable in the separate Workers screen.
5. Switch back to **Owner**. The read-only dashboard shows the changed
   call count; open **Morning Crew** to view the update without calling
   the dispatcher back.
6. If desired, return to Dispatcher → **Daily dispatch**, confirm
   resident access and work orders, then **Simulate urgent leak**.
   The emergency triggers a human safety hold (no automatic assignment).
7. Optionally open Document Intelligence to demonstrate synthetic
   invoice extraction. Its AWS document-processing pipeline is unchanged.

## Boundary and data handling

- Nine **fictional worker records** (Earl, Marcus, DeShawn, Troy, Calvin,
  Raymond, Darnell, Nate, Victor) and fictional call notes.
- The morning briefing is **simulated browser-only state**. No outbound
  calls, SMS, GPS, physical dispatch, AppFolio writes, payments or
  authentication. Refresh or reset clears call confirmations.
- Simulated role selection is not actual security. Real identity and
  role authorization stay in
  [Engine backlog #10](https://github.com/bluejaytg/trust-engine-monorepo/issues/10).
- The briefing's suggested daily plans are coordination notes; editing
  them **does not alter** underlying maintenance work orders. The
  separate T.R.U.S.T. Engine persistent dispatch API exists but is not
  connected to this hosted demo.
- Avoid entering real employee, contractor or resident details.
- The morning call sequence is **not** automated. The purpose is to let
  the owner or dispatcher record the real conversation and make follow-up
  decisions visible without repeated phone calls.
- Property sales/dispositions, portfolio planning and Justin's
  acquisition work are **future discovery topics**, not new prototype
  features.

## Validation

```bash
cd apps/web
npm ci
npm run lint
npm run typecheck
npm test
npm run build
VITE_API_BASE_URL=http://127.0.0.1:8000 npm run dev
```

The existing frontend requires a valid API base URL even for a fully
fictional operations demo. This localhost value is a non-working placeholder,
not a connected backend.

- `src/test/crew-briefing.test.tsx`: nine-worker coverage, dispatcher
  phone note editing, call confirmation, owner read-only reflection,
  reopening and reset.
- `src/test/operations-walkthrough.test.tsx`: established dispatcher,
  intake, and urgent-incident scenarios.
- `e2e/operations-demo.pw.ts`: Chromium browser sequence and
  review screenshots/videos from GitHub Actions.

On merge to `main`, the existing `Sync Bolt UI Mirror` workflow
refreshes `bolt-ui-mirror`. This is not an AWS deployment. Verify
the user-facing Bolt project after synchronization.
