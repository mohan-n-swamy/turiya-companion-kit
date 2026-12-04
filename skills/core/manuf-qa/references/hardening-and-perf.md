<!-- rigor: small -->
# manuf-qa — Cutting-Edge Hardening, Performance & Security Checks

Run alongside `layers.md` before stamping `manuf-qa` grade **A** or **A+++**.

## 1. Automated Hardening Sweep (required when the tool is available)

```bash
qa-hardening-audit <repo-root>
```

`qa-hardening-audit` is an optional tool, not shipped in this kit. Without it, run the checks in the table below by hand (SAST, dependency audit, secret scan, perf budget) and record the results.

Zero `CRIT` findings required for **A**; zero `WARN` (or explicitly documented exceptions) for **A+++**.

## 2. Security (OWASP Top 10 / SAST)

| Check | Requirement |
|---|---|
| **A01 Broken Access Control** | Every endpoint enforces auth + tenant/role scope; PostgreSQL RLS (`NOBYPASSRLS`) tested across roles |
| **A03 Injection** | Zero raw SQL string interpolation (`${...}`); parameterized queries only |
| **XSS / DOM** | Zero unescaped `dangerouslySetInnerHTML` / `innerHTML` |
| **Secrets & CORS** | Zero hardcoded keys/tokens; no `origin: '*'` with `credentials: true` |
| **SAST** | Run `semgrep --config auto` when installed (auto-invoked by `qa-hardening-audit`) |

## 3. Performance (DB + API + Frontend)

| Layer | Target & Proof |
|---|---|
| **PostgreSQL** | `EXPLAIN (ANALYZE, BUFFERS)` on top hot queries: zero `Seq Scan` on large tables; every foreign key indexed |
| **API / ORM** | Zero N+1 query loops; p95 primary endpoint `< 200ms` |
| **Frontend Bundle** | Main JS chunk `< 250KB` gzipped (flag accidental multi-MB imports) |
| **Core Web Vitals** | `LCP < 2.5s`, `CLS < 0.1`, `INP < 200ms`; zero `useEffect` fetch waterfalls |

## 4. Mutation, Fuzz & Interactive E2E QA

- **Mutation / Edge-Case Testing:** Line coverage alone is an AI illusion. On core state machines, commercial/money math, and auth/RLS guards, verify tests fail when a guard condition is inverted (mutation check) + test boundary/malformed/double-submit (idempotency) payloads.
- **Interactive Playwright + A11y:** Replay core user journeys per role (create → edit → reload → verify persistence); assert **0 console errors**, **0 uncaught pageerrors**, **0 failed 4xx/5xx requests**, **0 horizontal overflow at 375px**, and **0 critical/serious `@axe-core/playwright` violations**.
- **Visual Board Parity:** `ui-board-diff` (optional tool, not shipped in this kit; otherwise hand-made screenshots with animations frozen) side-by-side + diff PNGs saved in `<pack>/.qa/visual/*.png` and visually inspected.
