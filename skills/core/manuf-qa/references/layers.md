# manuf-qa — layer checks (load when scoring)

Procedure layers **1–7**. Layer 0 (inventory + plan baseline) stays in `SKILL.md`.

### 1. Pack fidelity (PRD ↔ design ↔ HLD/LLD ↔ components)

For each PRD impact / user journey:

| Check | Pass if |
|---|---|
| Screen coverage | Every PRD flow step has a `ui_screens` row + mock file |
| Non-goals respected | Specs do not add features outside PRD |
| HLD cites design SoT | architecture.md names `design/<files>` as visual source of truth |
| LLD = data contract | Types/fields in lld.md match data_contract field names **exactly** |
| Components implement packs | UI components' CODE/PLACEMENT reference `design/...` paths |
| No freehand UI in CODE | No parallel "redesign" or new design system invented in components |
| Verification recipes | verification.md includes design-fidelity + live-data checks |

**FAIL patterns:** mock path missing; LLD invents fields not in data contract; components say "build a card grid" without mock citation.

### 2. Design fidelity (auteur pack ↔ built UI — pixel & token exact)

Compare **rendered** built UI against each locked board in `design/` using `ui-board-diff <board> <built-url> <pack>/.qa/visual/<screen>-compare.png` (optional tool, not shipped in this kit; without it, screenshot the built UI and compare it against the locked board by hand, saving side-by-side PNGs to the same path).

| Axis | How to check | Pass |
|---|---|---|
| Rendered parity | `ui-board-diff` (or hand-made) side-by-side + pixel-diff overlay PNG at desktop (1440×900) and 375×812 mobile | Visual match to board; layout geometry, alignment, and proportions identical |
| Hierarchy | Primary headline / CTA / nav structure | Exact order, size, and weight as board |
| Layout geometry | Grid/flex structure, column widths, gutters, card proportions | Exact match (no "same family" approximation) |
| Tokens | Hex colors, CSS vars, font family/sizes/weights/line-height, padding/margins, border-radius, shadows | Exact values from `design/` tokens (zero invented Tailwind/default substitutions) |
| Chrome | Nav/sidebar/topbar/footer pattern | Exact match to board |
| Copy slots | Labels/CTAs/headers | Exact placement and density; no invented metrics |
| Anti-two-decker | Single live UI deck (never a dead `.dc.html` picture stacked above a bottom `live-panel-*` form) | Zero static mockup boards mounted above real controls; `ui-board-diff` compares the actual interactive surface |
| Anti-slop | `anti-slop-lint.sh` on built files | Exit 0 or justified exceptions |

**Method (required; use `ui-board-diff` when available, otherwise compare screenshots by hand):** For every screen in `ui_screens`, produce the comparison, save PNGs to `<pack>/.qa/visual/`, and **open/inspect every comparison PNG** with the Read tool. Reading TSX/HTML source alone is NEVER sufficient.  
**Grade per screen:** MATCH | DRIFT | MISSING  

Missing `<pack>/.qa/visual/*.png` evidence, any MISSING screen, or any visible DRIFT → cap overall grade at **C** (blocks merge; `manuf-qa-stamp.sh` enforces `.qa/visual/*.png` presence for `A`/`A+++`).

### 3. Data fidelity (contract ↔ wiring ↔ runtime)

| Check | How | Pass |
|---|---|---|
| Contract real SoT | data_contract lists API/DB/OB source per field | Sources named |
| NEEDS_LIVE_WIRE | Any such field has a component with STOP | Not silently shipped |
| Code wiring | Grep app for contract field names / fetch paths | Present |
| Dummy ban | Grep app+fixtures: `dummy|sampleData|fakeUser|lorem|placeholder|hardcoded demo|TODO: wire` AND bracketed template literals (`[site supervisor's email]`, `[Tool admin's name]`) in TSX + rendered `document.body.innerText` | Zero hits on prod paths |
| Runtime values | Hit live/staging endpoint or UI; values look real | Not fixture-only on prod env |

**Named failure:** "works with fixtures" ≠ production. For `env=prod` or "deploy production", **require live probe evidence**.

### 4. Execution fidelity (plan ↔ manufacture output)

Against `execution-plan.md` + `manifest.json` DAG:

| Check | Pass |
|---|---|
| Every component id built | Files from PLACEMENT exist; CODE intent landed |
| Order respected | No dep used before built |
| AFTER checks | Re-run key COMMANDS/EXPECTED from components |
| No silent plan patches | Diff vs pack: no "we decided to skip C3" without re-plan |
| Risks detection | Each risk's G-guard exists or is flagged open |

### 5. Performance

| Check | Method | Target (defaults; use pack verification.md if stricter) |
|---|---|---|
| Bundle / load | Lighthouse or network panel if URL | LCP &lt; 2.5s mobile-ish; no multi-MB dump |
| Main thread | Long tasks / jank on primary flow | No multi-second freezes on happy path |
| API | Timing of primary data fetch | Reasonable; N+1 / waterfalls named |
| Motion | prefers-reduced-motion; no scroll-listener thrash | Reduced-motion safe |

If no URL yet: static analysis only (heavy deps, image sizes in design, unbounded lists) and mark **UNVERIFIED** not PASS.

### 6. UI quality (A+++ bar)

Beyond fidelity:

- Full interactive states on primary controls (default/hover/focus/active/disabled/loading/error/success where applicable)
- Zero dead controls: every visible `<button>`, `DS.Button`, `DS.Input`, and `DS.NavRail` on a live route has a real handler (`onClick` / `type="submit"` / `onChange` / `onSelect`); E2E clicks top-of-fold CTAs, sidebar/mobile nav, and persistent `Sign out` (never bypassing the top viewport via hidden `data-testid` panels below the fold)
- A11y: focus visible, contrast, labels, alt
- Empty/error states exist for live data failures
- Mobile: no horizontal scroll on primary screens (`document.documentElement.scrollWidth <= window.innerWidth` at 375px)
- Browser runtime health: 0 console errors, 0 uncaught pageerrors, 0 failed 4xx/5xx API requests across primary flows
- frontend-taste dials from TASTE-BRIEF still respected (if you use that optional, unshipped skill)
- Process surfaces: joins drawn as spanning rows or a flow; each step carries its inputs with units, its exit condition and its duration; table and plain list / mobile / screen-reader order render from one data source; hairlines, not a full cell grid; a key on first use

### 7. Troubleshoot (only on FAILs)

For each FAIL, emit:

```
FINDING: <short title>
Layer: pack | design | data | execution | performance | ui
Severity: CRITICAL | HIGH | MEDIUM | LOW
Evidence: <file:line or URL observation>
Root cause: <one sentence>
Fix: <smallest next action — re-plan vs re-assemble vs wire SoT>
Owner skill: manuf-product-design | manufacture | frontend-taste | code
Verify: <command or probe that turns this green>
```

Do **not** re-author the whole pack unless root cause is plan-level. Prefer: wire data → fix one component → re-vendor mock if design was wrong.

## Modes (shortcuts)

### pack-only
**Deprecated here** — use **`manuf-design-qa`** for plan-only. If invoked, redirect.

### design-fidelity
Layers 0 + 2 + anti-slop-lint. Requires built UI vs design/ mocks.

### data-fidelity  
Layers 0 + 3. Grep + optional live fetch.

### full (default after assemble / pre-prod)
All layers 0–7.
