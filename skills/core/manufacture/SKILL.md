---
name: manufacture
pillar: rigor
description: |
  Use WHEN making a non-trivial CHANGE (not a fresh design) — a refactor, restructure, multi-part build, risky live flip, or before answering "is it good enough to deploy / ship?". Runs the §9 Manufacturing Protocol: Diagnose · Machine-into-parts · Fit-check-both-ends · Map-couplings · Harden-entries · Adversarial-verify · Pressure-test · Gate-the-ship. The adversarial-verify step (load-bearing — catches what mocked tests can't) is advisory (run the adversarial pass because it catches what tests miss, not because a hook forces it). SKIP WHEN: pure design with no code yet (use /council then /stress-test), or a trivial one-line/typo change. Triggers: "/manufacture", "manufacture this change", "machine this into parts", "restructure this", "is it good enough to deploy", "before claiming shipped", "risky live flip", "make this not drift".
---


# /manufacture — the Manufacturing Protocol (§9)

> For a non-trivial CHANGE. Machine it into parts that don't drift; record whether the advisory adversarial pass ran and what it found before claiming it ships. The ritual for taking a restructure from endless oscillation to served==built with zero regressions — adversarial verification catches bugs that a fully green test suite misses.

Canon: this skill’s §9 Manufacturing Protocol below. End-first specs define the END; §9 governs HOW the change is built.

## When to invoke

Any non-trivial change: refactor, restructure, multi-part build, a risky live flip, or before answering "is it good enough to deploy?". **Skip** a pure design with no code (→ `/council` then `/stress-test`) or a trivial typo/one-liner.

## Two modes

- **change mode** (default — `single` / `loop`): author-and-build a change from a goal + criteria. This is the §9 ritual below. Pass `args.goal` + `args.criteria`.
- **assemble mode** (`args.mode="assemble"`, `args.pack="specs/NNN-feature"`): BUILD a pre-authored pack. Orchestrator routes all work via role-based model routing (`coder` / `qa` / `adversary`; the optional `mcp-brain-router` provides these roles) — no hardcoded model names, no re-design.

  **QA requirements and current checks:**

  | Step | Gate | Mechanism | Block |
  |---|---|---|---|
  | **0a** | Mechanical pack | `manuf-pack-validate.sh` | Dispatch if INVALID |
  | **0b** | **Plan gaps (START)** | **`/manuf-design-qa`** → stamp `pack/.qa/design-qa.json` ≥ **A** · workflow checks agent PASS | Any assemble/dispatch if < A (workflow HALT unless PASS; no independent stamp check at assemble start) |
  | 1…N | Build components | router by tier | RED fit-check |
  | **N+1** | **Build/runtime QA (END)** | **`/manuf-qa`** → stamp `pack/.qa/manuf-qa.json` ≥ **A** · workflow checks agent PASS; your own merge gate (optional; not shipped) checks recognised pack-scoped commands | Recognised pack-scoped merge/push-to-main commands if < A; workflow HALT unless PASS |
  | **N+2** | Adversary + pressure | §9.6–9.7 (advisory) | Ship claim (advisory; no forcing hook) |
  | **N+3** | **Pre-deploy QA (PROD)** | **`/manuf-qa`** `--env=prod` → stamp **A+++** `env=prod` · your own deploy gate (optional; not shipped) checks recognised pack-scoped deploy commands | Recognised pack-scoped prod deploy commands if not A+++ + env=prod; claims remain agent discipline |
  | **N+4** | Served==built | claim-vgate / ship-verify | Prod "live" claim |

  1. **0a Validate** — `~/.claude/hooks/manuf-pack-validate.sh`.
  2. **0b Plan QA (HARD START)** — **`/manuf-design-qa`**, then:
     ```bash
     bash ~/.claude/hooks/manuf-qa-stamp.sh write design-qa specs/NNN-feature <GRADE>
     bash ~/.claude/hooks/manuf-qa-stamp.sh check design-qa specs/NNN-feature --min=A
     ```
     Workflow `manufacture.js` phase **Plan QA** HALTs unless the QA agent returns PASS after its instructed stamp check. No installed `manuf-design-qa-gate.sh` intercepts independent assemble-start claims/commands; `manuf-design-qa-ok` is not a wired bypass.
  3. **Implements UI from vendored packs ONLY** — read `specs/NNN/design/*`. Faithful translate.  
     - **FORBIDDEN:** re-auteur inventively; hand-roll parallel CSS; skip 0b.  
     - **ALLOWED:** re-fetch same locked handoff if file incomplete.  
  4. **Dispatches** components via the model router by tier. When spawning an executor, pass paths, not file bodies — the worker Reads them in its own window.
  5. **Fit-checks** BEFORE/AFTER. RED → HALT. Data-fidelity AFTER: grep dummy/placeholder on prod paths → RED. **UI-fidelity AFTER:** for every UI component, run `ui-board-diff <pack>/design/<board> <built-url> <pack>/.qa/visual/<screen>-compare.png` (optional tool, not shipped in this kit; without it, compare screenshots against the locked design by hand and save them to the same path) and inspect the comparison PNG before moving to the next component.
  6. **Build QA (HARD END · pre-merge)** — **`/manuf-qa`** on pack + built app, then:
     ```bash
     bash ~/.claude/hooks/manuf-qa-stamp.sh write manuf-qa specs/NNN-feature <GRADE> --env=local
     bash ~/.claude/hooks/manuf-qa-stamp.sh check manuf-qa specs/NNN-feature --min=A
     ```
     Workflow phase **Build QA** HALTs unless the QA agent returns PASS after its instructed stamp check. Installed your own merge gate (optional; not shipped) + `manuf-qa-check.py` require an A stamp for recognised merge and push-to-main commands with packs in scope. Typed human bypass: `manuf-qa-ok`. PR-ready claims are not stamp-gated.
  7. **§9.6 Adversary + §9.7 Pressure-test.**
  8. **Pre-deploy QA (HARD PROD)** — **`/manuf-qa --env=prod`** (live SoT probe). Grade must be **A+++**, then:
     ```bash
     bash ~/.claude/hooks/manuf-qa-stamp.sh write manuf-qa specs/NNN-feature A+++ --env=prod
     bash ~/.claude/hooks/manuf-qa-stamp.sh check manuf-qa specs/NNN-feature --min=A+++ --env=prod
     ```
     Installed your own deploy gate (optional; not shipped) + `manuf-qa-check.py` require A+++ with env=prod for recognised prod deploy commands with packs in scope. Typed human bypass: `manuf-prod-qa-ok`; the merge bypass does not unlock prod. `manuf-qa-stamp.sh` commit-binds stamps to `git rev-parse HEAD` (any commit after QA invalidates the stamp) and blocks `A`/`A+++` on UI packs without `<pack>/.qa/visual/*.png`. Then §9.8 claim-vgate / ship-verify.

  Author pack first with `manuf-product-design` (ends with `manuf-design-qa` + design-qa stamp before pack PR).

### Named failure modes (do not repeat)

| Symptom | Root cause | Correct fix |
|---|---|---|
| Prod UI ≠ auteur pack | Specs never bound to `design/`; hand-rolled CSS | Vendor mocks into pack; rebuild from pack |
| Dummy values in production | Fake numbers in contract; no STOP on NEEDS_LIVE_WIRE | Wire SoT; live V-gate; ban dummy tokens |
| Assemble re-ran auteur and drifted | Wrong assemble step 2 | Implement vendored files only |

## The ritual — run every step, in order (§9.6 is advisory)

**Inner chant: Diagnose · Machine · Fit-check · Map-couplings · Harden-entries · Adversary · Pressure-test · Gate-the-ship.**

1. **Diagnose** (§9.1) — hypothesis → trace in head → verify against REAL files → propose. Prove any reported gap is REAL before fixing it (phantom-gap guard). Write the diagnosis as each part's FUNCTION line; don't assert it. Get a second opinion on the diagnosis before machining (an advisor tool if you have one, else `delegate(role="adversary")` or a fresh reviewer). Call it again if one step goes red twice.

2. **Machine into parts** (§9.2) — decompose into parts, each owning ONE surface. Per part write a part-spec: `FUNCTION · BOUNDARY (owns / must-not-touch / must-preserve) · PLACEMENT (file:line)`. Commit per part; never bundle two surfaces.

3. **Fit-check both ends** (§9.3) — per part:
   - BEFORE: read the real slot (file:line), confirm interfaces/types match the spec. **Probe, don't assume.** reality≠spec → fix the spec first.
   - AFTER: build clean · own-tests green · FULL suite green (count moves by exactly the tests added) · preservation tests green · **no-drift diff** (confined to the part's files). Failed AFTER stops the line.

4. **Map couplings** (§9.4) — before touching shared state (cache/DB/API/in-memory), table it: `state · SET-by · READ-by(far-off) · breakage-if-not-set`. Make breakage structurally impossible where you can; else name + test the coupling.

5. **Harden entries** (§9.5) — every branch REJECTS foreign inputs, not just its own (contamination check). Defense-in-depth: ordering AND a per-branch guard — never single-point, the upstream classifier mislabels.

6. **Adversarial-verify** (§9.6 — THE LOAD-BEARING STEP, advisory). Spawn a `Workflow` with N diverse-lens refuters reading the REAL code. The adversarial pass should use a different provider than the author; it stays advisory. **Pick lenses by how the change can FAIL**, not redundant copies. Template:

   ```js
   // Workflow script — adapt lenses to the change
   const SCHEMA = { type:'object', additionalProperties:false, properties:{
     lens:{type:'string'}, breaks:{type:'boolean'},
     findings:{type:'array', items:{type:'object', additionalProperties:false, properties:{
       severity:{type:'string', enum:['CRITICAL','HIGH','MEDIUM','LOW','NIT']},
       file:{type:'string'}, line:{type:'integer'}, claim:{type:'string'}, repro:{type:'string'} },
       required:['severity','claim','repro'] }},
     summary:{type:'string'} }, required:['lens','breaks','findings','summary'] }
   const base = `Adversarially review <CHANGE> in <REPO>. Diff: git diff <BASE>.
   Read the real code (file:line). Find a CONCRETE way it breaks: file:line + reproducing input.
   Default skeptical. breaks=false only if you genuinely can't.`
   const lenses = [ /* choose: */
     {key:'mutation',  prompt:`${base}\nLENS=MUTATION/PURITY: does it mutate state the live path later reads?`},
     {key:'exception', prompt:`${base}\nLENS=EXCEPTION-SAFETY: can a throw escape into the live path? can the catch itself throw?`},
     {key:'control',   prompt:`${base}\nLENS=CONTROL-FLOW: does it change WHEN/WHETHER a live step runs? ordering, finally, early-return?`},
     {key:'coupling',  prompt:`${base}\nLENS=COUPLING: does it break a far-off reader of shared state (cache/DB key)?`},
     {key:'foreign-input', prompt:`${base}\nLENS=FOREIGN-INPUT: can an input meant for another branch reach this one via a mislabel (e.g. a complaint classified as a survey reply)?`},
     {key:'api-real',  prompt:`${base}\nLENS=API-SEMANTICS: does the external API ACTUALLY do what the code assumes? (verify against docs/behavior, the thing tests mock)`},
   ]
   // Route every adversarial lens to a different provider than the author (e.g. via the router's adversary role), not a same-provider native agent()
   // Add lenses: {key:'board-drift', prompt:'Compare rendered UI against design/ boards via ui-board-diff PNGs'} and {key:'real-sot', prompt:'Verify zero dummy/mock fallbacks on prod paths'}
   const v = await parallel(lenses.map(l => () => agent(`Call mcp__brain-router__delegate with role="adversary", mode="agentic", tools="read":\n${l.prompt}`, {agentType:'delegate-runner', schema:SCHEMA})))
   return { verdict: lenses.length > 0 && v.length === lenses.length && v.every(x=>x?.breaks === false && Array.isArray(x.findings))?'HOLDS':'HAS A HOLE',
            findings: v.filter(Boolean).flatMap(x=>x.findings||[]) }
   ```

   **Triage honestly:** real → fix + add a G-guard + re-verify with the exact attack named; false-positive → say why with evidence; **unverifiable-from-code (external runtime) → FLAG to the user with a live-check recipe, never assert.** Run a real Workflow pass, not prose — no hook forces this; the pass exists because it catches what mocked tests can't.

7. **Pressure-test** (§9.7) — run `/stress-test` 4Q+1Q on the assembled change. Iterate until the single best reason it fails is an explicit written tradeoff.

8. **Gate the ship** (§9.8) — get a second opinion first. An advisor sign-off from the author's own provider is a consistency check, not the adversarial pass. Gate **only after** assemble-mode steps 0b + N+1 (`manuf-design-qa` + `manuf-qa`) have passed their grade floors. Then: served==built via claim-vgate; read running container commit; Branch→PR→Merge→Deploy from main.  
   **Merge gate:** `manuf-qa` grade ≥ A (staging/local with evidence).  
   **Deploy/prod requirement:** stamp **A+++** + `env=prod`; installed your own deploy gate (optional; not shipped) checks recognised deploy commands with packs in scope (see assemble step 8). If prod probe impossible → FLAG user + do not stamp env=prod; never silent.  
   "Works with fixtures" ≠ merge/deploy.

## Eat the dog food

This protocol should be applied to itself: if the change is to your own tooling or gates, §9.6 still applies.

## Examples

- **"Restructure the resolver into one module"** → machine into N part-specs (one surface each), per-part fit-check before+after + no-drift commit, coupling-map the cache state, adversarial-verify each live flip, served==built.
- **"Is the off-hours reopen job good enough to deploy?"** → the adversarial-verify lens `api-real` asks "does the chat vendor's `status:'reopened'` call ACTUALLY reopen a resolved conversation?" — unverifiable from code → FLAG to the user with a live-check recipe, don't ship as proven.
- **"Add a survey-reply close branch"** → harden-entries: contamination-test the branch (can a complaint phrased as a survey reply reach the positive-close?), defense-in-depth (ordering AND per-branch exact-match guard), then the foreign-input adversarial lens before the live flip.

## Troubleshooting

- **Ship-claim discipline.** Before claiming a risky change shipped, report whether the advisory §9.6 adversarial Workflow pass ran and what it found. If it ran, fix real findings; prose ("I verified") is not evidence that it ran.
- **The adversarial pass found a "bug" that isn't real.** Triage: reproduce its `repro` against the actual code. False-positive → state why with evidence and move on; don't fix phantom findings (that's its own anti-pattern).
- **A finding is unverifiable from code (external API/runtime).** Don't assert it works OR that it's fine — FLAG to the user with an exact live-check recipe + a monitor signal. A third-party reopen/state-change API is the canonical case.
- **Full suite count moved by more than the tests I added.** Something else moved — a real regression or a shared-fixture bleed. Stop the line (§9.3 AFTER), find it before the next part.

## Related

- `manuf-product-design` (plan half — taste → auteur → vendor → HLD/LLD)
- **`manuf-design-qa`** (plan gaps — HARD assemble step 0b + pack PR gate)
- **`manuf-qa`** (build/runtime — HARD pre-merge + pre-deploy)
- `auteur` (`references/frontend-taste.md`, `references/react-animation.md` — UI pipeline; assemble never invents design)
- If your project has a brand kit: logos already in pack `design/brand/` from product-design; assemble embeds those files, never redraws the emblem
- This skill’s §9 Manufacturing Protocol (canon)
- `/stress-test` (§9.7) · `/council` · `/spec`
- `hooks/manuf-pack-validate.sh` · `hooks/manuf-qa-stamp.sh`
- your own merge gate (optional; not shipped) (pack-scoped merge ≥A) · your own deploy gate (optional; not shipped) (pack-scoped prod ≥A+++ env=prod); no independent design-QA start gate
- `hooks/claim-vgate.sh` (deploy claims)
- `workflows/manufacture.js` (assemble phases: Plan QA → … → Build QA → Adversary → Gate)

> **Domain auto-load (consolidated skills):** When a part touches React/UI (`.tsx`/`.jsx`/`.css`), coder reads `~/.claude/skills/auteur/references/react-animation-hard-rules.md` (+ your brand-kit reference on branded repos). When a part touches LLM calls, coder reads `~/.claude/skills/usage/references/llm-cost-hygiene.md`.
