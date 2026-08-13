# Frontend Dependency Audit

## Baseline

Node 22 reported 15 findings: 9 high, 4 moderate, and 2 low.

High: `brace-expansion`, `cross-spawn`, `flatted`, `glob`, `js-yaml`, `minimatch`, `picomatch`, `rollup`, `vite`.

Moderate: `@babel/helpers`, `ajv`, `esbuild`, `yaml`.

Low: `@babel/core`, `@eslint/plugin-kit`.

## Remediation decision

A disposable probe tested the broad audit remediation first. It reduced the count from 15 to 6 but did not produce a clean, verified dependency tree, so that result was not promoted.

The final branch uses a peer-compatible toolchain instead:

- Vite `^8.2.1`
- `@vitejs/plugin-react` `^6.0.5`
- ESLint `^9.39.5`
- `@eslint/js` `^9.39.5`
- `typescript-eslint` `^8.67.0`

Patched transitive dependencies were then refreshed. React runtime dependencies were not changed.

## Verified result

The controlled probe finished with zero npm audit findings and passed lint, TypeScript typecheck, Vitest, and the production build.

Use this local verification sequence after future dependency work:

```bash
cd apps/web
npm ci
npm run audit
npm run lint
npm run typecheck
npm test
npm run build
```

If a later refactor exposes a Vite 8 compatibility problem, compare against the parent of commit `2c1c91c896fe8049f2e4f874be78fe5866bd9aab`. Do not automatically accept a broad dependency rewrite; reproduce the advisory, update the owning dependency with compatible peers, and rerun the full verification sequence.
