# T.R.U.S.T. Operations — First-Pass Demo

## Sell the problem solved, not prototype completeness

**Problem:** owner coordinates morning calls, worker assignments, supplies,
resident access and midday surprises from home. Staff waits for callbacks.

**Demo answer:** one shared view of the work; the dispatcher makes calls and
updates jobs, and the owner sees the results without another phone call.

The first screen asks only **Owner** or **Dispatcher**. This is *simulated
role selection*, **not real authentication**. No credentials or real resident
records. Production authentication is explicitly deferred to
[Engine backlog issue #10](https://github.com/bluejaytg/trust-engine-monorepo/issues/10).

## 5-minute event demonstration (fictional data only)

1. Open `/operations`. Choose **Owner**. Show open jobs, what needs
   attention, move-in readiness and big-screen mode.
2. **Switch role → Dispatcher**. Work O2 House: confirm resident access,
   record a phone call with the HVAC worker, mark in progress, have the
   worker report completion, and let office staff verify the closeout.
3. Open **Maintenance intake**. Enter a fictional plumbing call and
   available appointment time. Return to Dispatch and see the new work
   order with a skill-matched worker recommendation.
4. Click **Simulate urgent leak**. The request appears immediately and
   requires human escalation; automatic assignment is blocked. Show the
   `11 AM–noon` checkpoint.
5. Switch back to **Owner**. Show that updated work and the emergency
   are already visible; no notebook handoff or callback required.
6. Link to existing **Document Intelligence** invoice upload to
   demonstrate evidence handling if time permits.

Synthetic fixtures: O2 House HVAC, Rental 14 painting/move-in, Rental 7
plumbing, plus a simulated urgent leak. Worker matching requires a known
skill and confirmed availability in the demo. There are no real calls,
GPS, AppFolio writes, payments, permissions, or autonomous decisions.

## Roles and data handling

- **Owner (simulated):** KPI overview, open work orders, exception alerts,
  read-only worker/dispatch and move-in views.
- **Dispatcher (simulated):** maintenance intake, crew availability,
  assignment suggestions, phone confirmations, access, closeout and
  event injection.
- Anyone can choose either demo role. This is a presentation device, **not
  an access-control boundary**. Do not enter real business or resident data.
- React state is in browser memory. Refresh or **Reset scenario** returns
  to fictionally seeded data. No persisted backend is called.

## Test & preview

```bash
cd apps/web
npm ci
npm run lint
npm run typecheck
npm test
npm run build
# Existing frontend bootstrap requires a URL, even for the offline demo.
export VITE_API_BASE_URL=http://127.0.0.1:8000
npm run dev
```

The automated `operations-walkthrough.test.tsx` checks role selection,
owner read-only behavior, dispatcher closeout, the urgent exception, role
switch-back and a new phone request that gets a trade-matched suggestion.

The `trust-engine-monorepo` draft PR #9 contains the **separate
development-only** persistent dispatch backend. It remains disconnected from
this presentation demo. Its `/v1/dispatch` route is disabled by default and
in production. No auth/provider should be configured for this demo.

**Keep both GitHub PRs draft until the owner previews and explicitly
approves merging.** This repo's `bolt-ui-mirror` sync runs on `main`; an
unmerged feature PR does not automatically update the existing Bolt project.
Preview from the feature branch or a separate isolated Bolt preview.

Existing Document Intelligence React routes, FastAPI processing, AWS
extraction and reconciliation remain unchanged.


For screenshots and recording without merging, open the latest
**Operations demo browser preview** GitHub Actions run on this feature branch
and download the `trust-operations-demo-browser-preview` artifact.
It contains the Owner view, urgent event, post-event Owner view,
and Playwright browser walkthrough videos. No real property data is used.
