<!-- rigor: small -->
# Detailed Reference (Progressive Disclosure)

   Verify with two tables, both in the pack, because the claim of MECE has to be provable: a **coverage table** (one row per entity, showing which screen captures its attributes and moves its states — collective exhaustiveness) and an **ownership matrix** (one row per entity, one column per screen, marked write or read, with no attribute written twice — mutual exclusivity).

   Worked example: an asset-management dashboard pack (`ENTITY-MODEL.md`, `SCENARIO-MATRIX.md`, `SCREEN-LIST.md`). There a narrative-derived inventory of 15 screens became 35 once entities were exhausted, and the frame found three entities nothing had — **vendor** (a warranty claim needs a counterparty), **contract** (renewal needs something to attach to), **asset model** (failure data needs somewhere to aggregate, or "is this SKU a lemon" cannot be asked).

3c. **ACTOR CAPABILITY CATALOGUES + END-TO-END FLOWS (HARD, same gate as 3b).** 3b proves every *entity* is represented. It does not prove any *person* can finish a job. Both axes are required, and they fail differently: an entity gap ships a fact nothing can record; an actor gap ships a product where each screen is defensible and nobody can complete their work.

   **One catalogue per actor**, named by role, not by persona. For each actor enumerate the **capabilities** they are hired to exercise — "run the connections estate", "decide repair versus replace", "close the quarter" — and for each capability write four things: the **steps in order**, the **screens and services** each step touches, what it **refuses** and why, and what is **blocked or undecided** with its owner. That last field is what stops a catalogue from reading as finished when it is not.

   **Then trace every capability end to end across screens.** A capability that needs four screens and has three is a broken journey, and it is invisible from any single screen's spec — each one looks complete on its own. This is where the sharpest defects live: the screen that owns a write is prompted as a read-only view, so the action exists in the model and has no surface anywhere.

   **Three checks that make the claim provable, all in the pack:**
   - **Every capability traces to at least one screen**, and every screen traces to at least one capability. A screen no capability needs is scope; a capability no screen serves is a hole.
   - **Every actor can complete every capability without leaving the product.** Where they cannot, that is a named gap with an owner, never a silence.
   - **Navigation is derived from jobs-to-be-done, not from the entity list.** Group the rail by what someone came to do. Governance sits apart and last, because it is a different room from daily work.

   **Also enumerate the ladders and the refusals as first-class artifacts.** Where a decision walks options in order (a fulfilment ladder, an escalation chain), write the rungs, what each reads, and what makes it refuse to pass — a ladder whose rungs are implicit gets skipped straight to the expensive option. And keep a single **refusals catalogue**: what the product will not do, why, and which service enforces it. Refusals scattered across screens get quietly designed away one screen at a time.

   Worked example: this frame produced per-actor catalogues for employee, manager and HOD, IT lead, finance, security and sysadmin, and leadership, plus a fulfilment ladder and a refusals catalogue. The actor pass found what the entity pass could not: capabilities whose owning screen existed but had been specified as a view.

3d. **THE TWO WALKS AND THE SECOND READ (HARD, before any screen is drawn — 2026-11-23). This step is the `product-walk` skill: invoke it.** It adds to this skill and does not replace any other step. 3a to 3c prove the map covers every flow, entity and actor. They do not prove that a person can act, verify and report, or that a step says what its screen shows. The two walks do. The method is in `~/.claude/skills/product-walk/references/walk.md` and the principles are in `~/.claude/skills/product-walk/references/principles.md`. Read both before walking.

   - **Principles first.** The product has one principles file, locked by the owner before the walk starts. Every reader cites it.
   - **Re-engineering first.** Where the product replaces a process that already runs, run the `five-step` skill on it before anything is mapped: question every requirement, delete, simplify, speed up, automate, in that order. Only what survives is mapped.
   - **Walk forwards, box by box.** A big box is a life stage. A small box is one person making one decision or taking one action. Both get a map, written from the side of the person in the box. Every box, every element in it and everything a person tracks is defined by seven questions: why, who, what, when, where, how, how much. Every element has two screens: the one it is brought on and the one it is used on. Master data is an element: one list for the whole product says who keeps each rate, list, template and limit, on which screen, and how it is first loaded.
   - **Eleven subjects, every walk (2026-11-25).** The counts cannot see a subject the map never raised. So nine subjects are answered in the map, or written "not needed" with the reason: the whole set (the programme, the fleet), readers who only watch, measures, feeders, a dossier per main entity, time, uploaded evidence, rules, and exits. Two more are made by code: the hand-offs inside each stage and a checklist per person. An open subject counts in W2. The list is in `~/.claude/skills/product-walk/references/walk.md` section 13.
   - **Pivot the map around each person.** Every row that names them, in order, is the flow that is theirs. It gives their home, their messages and their walkthrough.
   - **Walk backwards, one sheet per actor,** against that flow. Who and when. Each need in their words. Every need sorted into three views: act, verify and report. Each view has fixed checks, and each check is answered yes, no or not needed, with a quote.
   - **Then one sheet per step.** The nine-line step sheet, then the five-word test: lean, simple, elegant, efficient, thoughtful.
   - **The second read.** Every "no", every failed word and every proposed cut is attacked by a different provider than the one that made it. A claim refuted with a quote is dropped.
   - **Three checks against the world.** One outcome number with a baseline and a target. Each role's flow confirmed by a named person who holds the role, or waived by the owner with a reason. The size of the map, its adds and its cuts recorded every round.
   - **What comes back.** The PRD text, flow charts (whole product, per stage, per person), each person's flow, user stories, the screen list with what each screen does and why, screens in words, the master data list, the must-not list, a checklist per person, the hand-offs per stage and the reader matrix. Shapes: `~/.claude/skills/product-walk/references/outputs.md`.
   - **Done is counts, not a judgement:** the eight counts of `~/.claude/skills/product-walk/references/walk.md` at zero, and two rounds running that find nothing new. A round that finds something does not count as one of the two, so a walk whose first round found anything has at least three rounds.
   - **The walk writes drafts and questions. It cuts nothing, rules nothing and locks nothing.** A need with no view, and a view with nothing in it, each go to the owner as one question with a recommendation.
   - **Workers run with tools off.** What a worker must read goes inside the prompt, never as a path. Keep each prompt under the target model's context limit.
   - **Scaling.** A small feature gets the same sheets for its few roles and steps, by one reader and one attacker, in one sitting. The full fan-out is for a product-sized PRD.

   **The walk comes before lock gate #1, for every PRD.** Written here or adopted, the PRD is locked only after the counts are zero (step 3e). A PRD that was locked before this rule keeps its lock: each fix the walk finds there is a dated revision under it, ruled by the owner (see "The design writes back to the PRD"). Either way step 4 does not start until the counts are zero.

   **The counts are one fixed file, checked by a script (or by hand).** Every walk, one sitting or fan-out, writes `walk/counts.json`: one entry per round with the walker, the attacker, the eight counts and the number of new claims that stood. A check passes only when the last round's counts are all zero, the last two rounds added no claim that stood, and no round used one provider for both reads. It also needs the three checks against the world. Treat a pack with an unfinished walk as not ready. The file's shape is in the `product-walk` skill's `references/walk.md` (section 8), if installed.

   A pack with no step that a person takes (backend-only) records step 3d as not needed, with its reason (at least 15 characters), in `walk/counts.json`. If a person acts on its output, checks it or reads it, the walk applies. A slice pack points at the product folder's walk in the same file.

   The sheets, the claims and the counts go under `walk/` in the pack folder. They are words. No mock-up, schema or code is made at this step.

3e. **USER LOCK GATE #1 (after the walk).** Check the walk counts. When they pass, recommend lock and present PRD + PR-FAQ with the counts. Loop until the user explicitly answers LOCKED. Then stamp both files with a `Locked: YYYY-MM-DD by <user>` line. Stamp ONLY on explicit user lock — self-stamping defeats the gate; `manuf-pack-validate.sh` REJECTS an unstamped pack. Never recommend lock while the check fails: put what is open to the user as questions instead.

   **After the lock the order is fixed: the design and the UI first (step 4), then the architecture (HLD, LLD, components).** The architecture is written from the locked design, never the other way round.

4. **UI design (UI builds only) — taste → auteur → vendor** (never skip A or B):

   **4a. The brief first (HARD): kit by audience, then one of two briefs.** Pick the brand/design kit before anything is designed: the organisation's kit for official work, a personal kit for the user's own surfaces. Record the kit and its ids in your project's rules file. The screens go in their own dated surface project that inherits the kit.

   - *Marketing page, landing page, portfolio:* Load `frontend-taste` (optional skill, not shipped in this kit; without it, write the brief by hand from the PRD). Emit Design Read one-liner + dials (`DESIGN_VARIANCE` / `MOTION_INTENSITY` / `VISUAL_DENSITY`) + genre/tone from locked PRD.
   - *Product UI (dashboards, tables, app flows, admin forms):* do not load `frontend-taste`. Its own description excludes product UI, and the kit already fixes what the dials would set. Build the brief from step 3d instead: per screen, the posture and the step sheet's lines (what it shows, what it says, what they do, when it goes wrong), then the product's house rules. Most packs from this skill are product UI.

   Both kinds: Anti-slop preflight (no Inter-default, purple mesh, invented metrics, em-dashes in UI copy). Write `design/TASTE-BRIEF.md`. The file keeps that name for both kinds, because the validator looks for it.

   **4a′. Brand-kit vendor (HARD when the product is brand-facing).** If the PRD is for an organisation with a brand kit (internal ops, customer, dashboard/landing):
   ```bash
   bash ~/.claude/skills/auteur/scripts/vendor-brand-assets.sh \
     specs/NNN-feature/design/brand
   ```
   Append to `design/TASTE-BRIEF.md` a `## Brand assets` section listing paths under `design/brand/` + palette from your brand kit. Load the kit's prompt block for every later auteur call. **Never invent/redraw the brand emblem.**

   **4b. auteur second (HARD).** Screen inventory **from step 3b's entity model and scenario matrix**, never from the PRD narrative directly. One `auteur` call per screen. **Every prompt MUST open with TASTE-BRIEF** (+ brand block when 4a′ applied). First screen creates Claude Design project; later screens use `--project`. Save with `--out specs/NNN-feature/design/`.

   **Which tool, by login.** `auteur` may be available only on some logins or accounts. Where it cannot run, generate in Claude Design through whichever tools that login has, into a surface project that inherits that login's copy of the kit, and vendor the files the same way. Wherever this skill says auteur, read the Claude Design route for the login in use. The rules do not change with the route: one screen per call, the brief first, the kit named in the prompt, the server copy as proof.

   **4c. USER LOCK GATE #2** — present packs; iterate until LOCKED. Stamp `ui-flow.md`: `Locked: YYYY-MM-DD by <user>`.

   **4d. Vendor (HARD).** Every screen has a file under `design/`. Name the **data-contract** file (e.g. `design/tower-data.js`). Field names/types + **real SoT** (API path / table / OB). Missing live value → `"status": "NEEDS_LIVE_WIRE"` and owning component STOP — do not invent production numbers.

   Backend-only → skip 4a–4d only; PRD/PR-FAQ/locks stay mandatory.

Only locked Phase 0 feeds the design half. **auteur runs HERE only.** Assemble **implements** `design/` — does NOT re-run auteur inventively and does NOT hand-roll CSS that diverges from the pack.

## The job (what the planner produces)

Given a **locked Phase 0**, the planner delivers a **pack** in `specs/NNN-feature/` covering the full arc:

1. **Design direction + diagnosis** (§9.1) — the WHY. Hypothesis, root-need, phantom-gap check (prove any claimed gap is real by citing the actual surface, not memory). Design-it-twice: two approaches considered, one chosen with rationale.
2. **Architecture / HLD** — deep modules (simple interface, powerful impl), information hiding, boundaries, dataflow. Pull complexity down; define errors out of existence.
3. **LLD** — interfaces, types, signatures, contracts. The exact shapes each component plugs into.
4. **Decomposition into parts** (§9.2) — each component owns exactly ONE surface. FUNCTION · BOUNDARY (owns / must-not-touch / must-preserve) · PLACEMENT (file:line). One part = one commit.
5. **UI-flow** (product builds) — screen inventory, flow/state machine, per-screen inventory, map each screen to **locked vendored mock** in `design/` + data-contract + taste dials + theme. **Every ui_screen row lists `mock: design/...` and `data_contract: design/...` — both files on disk.**
6. **Fit-check preconditions/postconditions** (§9.3) — per component, exact BEFORE-slot checks and AFTER-seat checks.
7. **Coupling map** (§9.4) — every shared state (Redis/DB/API): set-by · read-by(far-off) · breakage-if-stopped. Prefer structural prevention.
8. **Entry-hardening** (§9.5) — each component's entry-guards (reject foreign inputs, not just accept own).
9. **Risks** — per component + whole: how-it-fails · blast-radius · mitigation · detection G-guard. A failure mode with no detection is a future patch — name it or flag it.
10. **Execution sequence** — DAG with dependencies, gates between components, rollback.
11. **Verification** — end-to-end checks + served==built recipe (§9.8).

Steps 9.6 (adversary) and 9.7 (pressure-test) are NOT done by the planner — the planner is blind to your live runtime. They run at **assemble-time** (Opus, brain-router refuters). The planner WRITES the recipes; Opus RUNS them.

## Design doctrine the planner MUST apply (baked into every component)

The planner does not just decompose — it decomposes **minimally and solid**:

- **YAGNI ladder** (`rules/code-minimalism.md`) — every component walks rungs 1→6, stops at the first that delivers: (1) does it need to exist · (2) stdlib · (3) native platform · (4) already-installed dep · (5) one line · (6) minimum that works. Descending "to be complete" IS the bloat trap. Each component records its **rung** + a `floor:` upgrade-trail note for anything deliberately deferred. New dependency (rung 5) = flag it; assemble-time `dep-gate.sh` needs `dep-ok`.
- **Deep modules** (Ousterhout) — simple interface over powerful implementation; information hiding; define errors out of existence (design the API so the error can't occur, don't just handle it).
- **Non-negotiable floor** (never cut to save lines): input validation, data-loss handling, security (`escapeHtml` before `innerHTML`; OAuth≠API-key; no secret leakage), a11y, loud error surfacing.

## The executor-proof component contract (the granularity gate)

Every `components/CN.md` MUST carry all 7 fields — this is what makes it un-er-able:

| Field | Kills the ambiguity |
|---|---|
| **1. PLACEMENT** — exact `file:line` anchor | no "find the right place" |
| **2. CODE** — verbatim before/after diff OR full-file content | the code IS the spec, not "write code that does X" |
| **3. COMMANDS** — exact strings (build/test/lint) | no "run the tests" — the literal command |
| **4. EXPECTED** — exact expected output of each command | executor diffs actual vs expected, can't misjudge pass |
| **5. PRECONDITIONS** — what must be true before start | halt if slot ≠ expected — no coding against a wrong slot |
| **6. POSTCONDITIONS** — binary checks (grep returns 0, test count +N) | pass is binary, no judgment |
| **7. STOP** — the halt condition | any check red → halt, don't improvise |

Plus per component: **tier** (which brain-router complexity the worker uses — see below), **rung** (YAGNI), **deps** (component ids it needs first). If a component can't be reduced to these 7 fields with zero freedom, it is **too big → split it further.** The assemble-time validator checks structured field labels; real CODE/COMMANDS and zero freedom require planner review and executor fit-checks.

## Worker tier (brain-router delegation)

Each component is tagged with a **brain-router complexity** so `/manufacture assemble` dispatches it via the canonical `smart()`/`delegate()` cascade — NOT a hardcoded model. Tags (`cc-multi-brain` L5):

- `cheap` → the cheapest capable model — mechanical edit, boilerplate, rename, config
- `code` → the router's coder order, falling back on exhaustion — logic, algorithm, standard implementation
- `adversarial` → the router's adversary order (never the caller's own provider), with adversarial review rigor; the review goes to the provider that did not write it — security-sensitive, tricky control-flow, agentic
- `native` → Sonnet/Haiku in-session — needs THIS repo's context + tools

The tags are unchanged; `manifest.json` and assemble still use them. Who answers each tag is the router's setting. The cascade auto-escalates on `exhausted=true`. A executor-proof spec means even the `cheap` tier can't err — the tier is a cost lever, not a safety net.

## The pack layout (the output contract — Fable & Opus both write exactly this)

```
specs/NNN-feature/
  prd.md             # Phase 0: objectives · users · functionality · flow · non-goals · metrics + Locked: stamp
  pr-faq.md          # Phase 0: working-backwards announcement + FAQ + Locked: stamp
  design/            # Phase 0: locked auteur mocks, vendored; its data file = the STATE CONTRACT
  spec.md            # WHAT/WHY + ## End-State + ## Success Criteria (has both headings the validator checks)
  architecture.md    # HLD: deep modules, boundaries, dataflow, design-it-twice rationale
  lld.md             # LLD: interfaces, types, signatures, contracts — consumes design/ data contract verbatim
  manifest.json      # MACHINE CONTRACT — components[] · DAG · tier · order (Opus reads this)
  ui-flow.md         # screens · flow/states · component inventory · mock↔screen map · theme anchor + Locked: stamp
  components/
    C1.md            # executor-proof (7 fields) + tier + rung + deps
    C2.md ...
  execution-plan.md  # sequence, inter-component gates, rollback
  risks.md           # per-component + whole: fail · blast · mitigation · detection-guard
  verification.md    # end-to-end checks + served==built recipe
```

`manifest.json` shape (the deterministic seam — Opus parses this, not prose):

```json
{
  "feature": "NNN-feature",
  "authored_by": "fable-5 | opus-4-8",
  "components": [
    { "id": "C1", "surface": "auth middleware", "spec": "components/C1.md",
      "tier": "adversarial", "deps": [], "order": 1,
      "checks": ["npm test -- auth", "grep -c TODO src/auth.ts == 0"] }
  ],
  "ui_screens": [
    { "id": "S1", "name": "Login", "mock": "design/login.jsx", "data_contract": "design/tower-data.js" }
  ]
}
```

## Steps (Phase 0 in-session with the user; design half by the planner brain)

1. **Resolve feature slug** (2-4-word kebab) + **next NNN** = `max(specs/NNN)+1` zero-padded.
2. **S/H/A — author `prd.md` + `pr-faq.md`** (see Phase 0 above).
3. **REVIEW THE DRAFT WITH THE USER** — get a second opinion on the PRD first (an advisor tool if you have one, else `delegate(role="adversary")`) and bring its points to the user with yours. Then run the AskUserQuestion loop; surface your own weakest points first; revise until the user says the draft is ready to walk. No stamp yet.
3.1. **Flows, entities, actors, then the two walks** (Phase 0 steps 3a to 3d). Write `walk/counts.json` after every round.
3.2. **USER LOCK GATE #1** (Phase 0 step 3e) — the walk counts pass first. Then the user explicitly answers LOCKED; stamp `Locked: YYYY-MM-DD by <user>` in both files.
4. **P — taste → auteur → vendor** (UI builds only) — `design/TASTE-BRIEF.md` via frontend-taste (optional skill, not shipped in this kit; without it, write the brief by hand from the PRD); `auteur` with brief embedded; GATE #2 LOCKED → vendor `design/`, real SoT data-contract, stamp `ui-flow.md`. Backend-only → skip; gate #1 mandatory.
5. **Diagnose (§9.1)** — read the REAL surfaces (no memory). Prove any claimed gap is real. Design it twice; get a second opinion on both options, then pick one with rationale. Write `spec.md` End-State + Success Criteria FIRST, derived from the locked prd.md §Impact, so the validator's heading check passes.
6. **Architect** — `architecture.md` then `lld.md`. LLD consumes `design/` data contract **verbatim** (same field names, types, live SoT). **Never re-derive shapes. Never invent a parallel UI system.** HLD names which `design/` files are visual SoT per surface.
7. **Decompose (§9.2)** — one surface per component; YAGNI + deep modules; each `components/CN.md` has all 7 executor-proof fields + tier + rung + deps.

   **UI component CODE rules (HARD):**
   - CODE/PLACEMENT for any visual surface **references** vendored mock path (`design/S1.html` etc.) and implements structure/token intent from that file — translate to app stack, **do not redesign**.
   - Forbidden on production paths in CODE: `dummy`, `placeholder`, `sampleData`, `lorem`, `fakeUser`, hard-coded demo metrics, `TODO: wire later` without STOP.
   - Live data: name real fetch/query; EXPECTED asserts non-placeholder values (or explicit empty state).
8. **Map couplings (§9.4) + harden (§9.5) + risks** — `risks.md`. Include risk: "design pack not implemented" + "dummy data in prod" with detection G-guards.
9. **Sequence** — `execution-plan.md` + `manifest.json` + `verification.md`. verification.md MUST include: design-fidelity check (DOM/screenshot vs `design/` mock) + live-data check (no dummy tokens on prod path).
10. **Do NOT write `tasks.md`** — pack IS the task list.
11. **Validate** — `~/.claude/hooks/manuf-pack-validate.sh specs/NNN-feature` → `VALID`. Enforces Phase 0 locks + vendored design/ + data_contract + TASTE-BRIEF. Never bypass. It also runs `walk-check.py` on the walk's counts.
11a. **Plan QA (HARD)** — run **`manuf-design-qa`** on the pack. Finds **gaps in the plan itself** (PRD journeys missing screens, HLD/LLD not citing design/, components without mock refs, dummy without STOP, verification holes). Grade ≥ **A** required before pack PR / "ready to assemble." **Stamp required** (assemble start gate reads it):
     ```bash
     bash ~/.claude/hooks/manuf-qa-stamp.sh write design-qa specs/NNN-feature <GRADE>
     bash ~/.claude/hooks/manuf-qa-stamp.sh check design-qa specs/NNN-feature --min=A
     ```
     Grade &lt; A → fix pack, re-validate, re-run design-qa. Do not hand off a hole.
11b. **Cross-pack coherence (MANDATORY when the repo has >1 pack)** — run `python3 ~/.claude/skills/manuf-product-design/tools/lint-pack-coherence.py <repo-root>`; must print `COHERENCE: ALL THREADS HOLD`. Checks the seams a single-pack validator can't: T1 gate-chain closure (no orphan FROM-gates), T2 enum/symbol declared-before-use across packs, T3 every Replace-anchor resolves against prior-pack authored code, T4 precondition greps resolvable, T5 component ids unique within each pack + DAGs, T7 golden-thread lifecycle trace (define `specs/golden-thread.json` = ordered [action, from, to] hops for multi-stage products), T8 shared-surface coupling map (any file edited by ≥4 packs = HOTSPOT → that pack's checks MUST rerun the FULL prior suite). This is the two-bridge-heights guard: packs authored in sequence WILL drift at the seams without it (occ-pm 2026-07-06: caught a nonexistent-gate anchor and a prose-only retarget that would have HALTed assembly mid-pack-4). A MISS is a planner bug — fix the SPEC, never the linter.
12. **Commit + push + PR the pack (end of cycle — MANDATORY).** The pack is a durable
    on-disk artifact (design-discipline §8b) — it must be git-versioned so a fresh
    `/manufacture assemble` session reads it clean, and so a concurrent session can't
    lose it. On the default branch, branch first. Stage ONLY the pack dir (never `-A`
    — a concurrent session may share the repo):
    ```
    git checkout -b specs/NNN-feature-pack      # if on default branch
    git add specs/NNN-feature/                   # specific files only
    git commit -m "specs/NNN: <feature> design pack (<one-line what>)"   # + Co-Authored-By trailer
    git push -u origin specs/NNN-feature-pack
    gh pr create --title "specs/NNN: <feature> design pack" --body "<what · scope · pack contents · next: /manufacture assemble NNN-feature>"
    ```
    If the repo has no GitHub remote, commit + push the branch and skip the PR (note it).
13. **Report** — get a second opinion on the finished pack first, fix what it finds, then report created paths + PR URL + grades:
    - `manuf-design-qa` grade (must be ≥ A) + stamp at `specs/NNN/.qa/design-qa.json`
    - Next: `/manufacture assemble NNN-feature` (which re-runs design-qa at step 0b, then build, then `manuf-qa` before merge/deploy)

## Handoff to assemble (the discontinuous seam)

The planner's session ENDS here (Fable dies; or Opus stops). The pack sits in `specs/NNN/` as a durable artifact. Later, a fresh Claude Code session runs `/manufacture assemble NNN-feature` — Opus reads the pack cold, implements the vendored `design/` mocks (auteur already ran at Phase 0 with the user), dispatches each component via brain-router, fit-checks, adversary-verifies, gates. Opus NEVER re-designs; on a red check it HALTS and reports back so you re-run the planner. Fable stays the sole brain.

## Examples

**Example 1 — Fable authors, then assemble**
> User: `/manufacture product-design add a saved-searches feature to the dashboard`
> Action: resolve slug `saved-searches` → next NNN=`003`. Phase 0 in-session: prd.md + pr-faq.md → flows and the two walks to zero counts → user LOCKED → 3 auteur mocks iterated → user LOCKED → vendored `design/` (data contract named). Then the design half (Fable if credits, else Opus) produces spec.md (End-State + SC-001… from §Impact), architecture.md, lld.md, 6 executor-proof components, ui-flow.md (mock↔screen map), manifest.json, risks.md, verification.md.
> Report: "Pack authored at `specs/003-saved-searches/`. Next: `/manufacture assemble 003-saved-searches`."

**Example 2 — a component isn't executor-proof**
> A `components/C4.md` says "implement the filter logic" with no verbatim code, no exact command.
> Result: the validator (`manuf-pack-validate.sh`) rejects missing structured field labels, but cannot prove their bodies contain verbatim code or exact commands. Review C4; split it into C4a (the parser, verbatim) + C4b (the wiring, verbatim), each with all 7 fields. Granularity is the point.

**Example 3 — backend-only build (no UI)**
> User: `/manufacture product-design migrate the ingest worker to batched writes`
> Action: no UI → mock step skipped, `ui-flow.md` omitted (and `ui_screens: []` in manifest). prd.md + pr-faq.md + lock gate #1 stay mandatory. Everything else identical.

## Troubleshooting

- **"Fable returned `stop_reason:"refusal"`"** — the prompt was too prescriptive (micro-steps / caps-lock) or hit a safeguarded topic. Re-run at goal level (state outcome + the output contract, not a step recipe). Headless runners get no auto-reroute — handle refusal explicitly.
- **"the validator rejected the pack's spec"** — `manuf-pack-validate.sh` checks `spec.md` for End-State and Success Criteria headings at pack validation; it does not verify populated content or block spec writes. The planner must fill those FIRST (step 2), backward from the gold, with real content, not [NEEDS CLARIFICATION].
- **"the validator rejected my pack"** — a component is missing one of the 7 executor-proof fields, or a risk has no mitigation/detection, or `manifest.json` DAG is malformed, or a ui_screen lacks a `mock` (legacy `auteur_prompt` still accepted), or Phase 0 is unlocked (prd.md / pr-faq.md missing their `Locked:` stamp, or ui_screens declared with an empty `design/`). The rejection names the exact field. Fix the pack — and NEVER self-stamp a lock the user didn't give; the stamp is reviewed in the pack PR.
- **"coherence linter reports MISS"** — a cross-pack seam is broken: a Replace-anchor no longer matches prior-pack code (T3), a gate/status symbol is used before its schema pack declares it (T2), or a lifecycle hop was never authored (T7). Fix the offending pack's spec and re-run; do NOT weaken the linter or hand the pack to assemble — the executor will HALT exactly where the linter said.
- **"Opus re-designed instead of building"** — that's a bug; assemble mode is pure orchestrator. Opus must consume the pack as-authored and HALT on a red check, never patch the plan. Re-run the planner (Fable/Opus) to fix the design.

## The design writes back to the PRD (2026-08-22 — the loop that makes this work)

**A locked PRD is locked, not finished.** Lock stops churn; it does not mean the document is correct. The act of specifying screens and service contracts *discovers* product decisions that no amount of further thinking about the PRD would have surfaced — because they only become visible when something has to be drawn or a query has to be written.

**Keep a dated revision table at the top of the PRD.** One row per revision: number, date, the decision, and — the load-bearing column — **what it changes downstream**. The lock stamp stays; revisions accumulate under it. In a real pack this ran to twenty-three revisions inside two days, every one of them a genuine product decision rather than a correction of sloppiness.

**What the design found that the PRD could not:**

| Discovered by | Revision it forced |
|---|---|
| Modelling entities: nothing housed a phone number or an AMC | A **fifth master list** had to exist; they were being smuggled into hardware and contracts, and both smuggles break something |
| Writing the depreciation policy | The depreciation decision taken one revision earlier **broke a replacement trigger** — a 3-year life at 5% salvage made *every* repair exceed 50% of book value. Arithmetic, invisible in prose |
| Specifying a holder field | A null holder and an org-held holder are **different facts**; collapsing them silences the orphan-detection queue on exactly the rows it exists to catch |
| Writing a service contract | A queue keyed on the pool state **returns zero rows forever** and renders as drained rather than broken |

**Three rules that keep the loop honest:**
1. **Propagate every revision the same day.** A revision recorded in the table but not swept through the pack is worse than no revision: the pack now contradicts itself and the next reader trusts the wrong copy. One sweep found **sixteen files** still gating on a rule that a revision had overturned.
2. **Annotate dated snapshots, never rewrite them.** Where the pack quotes an external source as a dated copy, keep the original text and put the amendment beside it. Rewriting the quote falsifies the record of what the source actually said.
3. **A revision that closes an open question must close it everywhere**, including the `blocked or undecided` fields that named it. Files that still say "undecided" after the decision are how a settled question gets re-litigated a week later.

**The corollary for sequencing:** do not treat "PRD locked" as permission to stop asking the user product questions. The design phase generates them faster than the PRD phase did. Budget for it, and put the answers in the table.

## Prompt audit — before a single slot is spent (2026-08-22, hard-won)

**The economics force this.** Generation is serialised per account: one screen at a time, 5–20 minutes each, no fan-out. A defect caught in the prompt costs nothing. The same defect caught after generation costs the whole slot again.

**Audit each screen prompt against the pack, and make every finding survive a refuter.** An unrefuted audit inflates: a false defect triggers a needless rewrite of a prompt that was correct. In practice roughly 1 in 8 claimed defects does not survive refutation, and the single biggest source of false positives is **an id namespace collision** — two documents both numbering things `R1..R23` (revisions vs reports). Make the refuter check which file an id came from.

**The five defect shapes worth hunting, in priority order:**

| Shape | What it looks like |
|---|---|
| **A contradicts the pack** | The prompt still encodes a rule a later revision overturned |
| **B missing a binding rule** | The screen genuinely needs it and the preamble does not carry it |
| **C scope drift** | Prompt scope disagrees with the screen list, or omits a write the screen solely owns |
| **D a query specified to return nothing** | The sharpest and least visible. A queue keyed on the wrong state renders **drained rather than broken**. Also: a column ordered against data nothing captures |
| **E blast-radius line missing** | Every prompt must open `Create ONLY the file "<name>". Do not create, edit or restyle any other file in this project.` |

**Three cross-file patterns to check explicitly** — each is one bug, not N:
1. **Prompts stale against later revisions.** If the prompt set says it was written against R1–R10 and the pack is at R21, that is one un-run sweep, not eight screen bugs.
2. **Screens that own writes prompted as read-only views.** Diff each prompt against the screen list's "owns the writes for" column. This left one product with no screen able to revoke a grant.
3. **Unknowable figures ordered as if computable.** A generic "show absences honestly" line is inert — nothing tells the generator *which* figure is unknowable, and each looks computable in a mock. Name the specific figure in each prompt.

**Applying the fixes: never bulk string-replace.** Audit output contains commentary (`Replace the closing line with:`, `the auditor's fix over-reaches`, `file:line` citations). A broad automated apply pastes that INTO the prompt, and a prompt carrying audit prose generates a wrong screen with no visible clue why. **Sweep before committing:**
```bash
grep -ln '^Replace \|^Insert \|^Add to \|^Apply the\|the auditor\|proposed fix' prompts/*.txt
```

**Never run an audit concurrently with edits to the files it reads.** Agents read mid-edit and report defects against a file state that never existed. Finish the edits, then audit.

**Coverage claims must separate two states.** "No defect reported" is not "audited clean". Say which screens were *examined and clean* and which were *never in scope*; silence about an unexamined screen is not evidence. The shell every other screen inherits is the one that most often falls outside a scope built from "unspent" prompts.

## Screen generation — the async-verification contract (2026-08-22, hard-won)

The design tool returns **long before** the work is done. Everything it tells you at that moment is worthless.

**`--timeout 1200`, always.** The CLI default is 240s. Observed fill times run to 17 minutes. When the watchdog fires it **kills the browser and destroys the generation in flight**, leaving *no file at all*. That failure is indistinguishable from a service outage and has been misdiagnosed as one more than once. **Check the flag before blaming the service.**

**Not evidence, any of it:** exit code 0, a `done` banner, a reported KB figure, a handoff URL. All are produced when nothing was generated.

**The server is the source of truth; the local `--out` copy is a cache written before the body exists.**

**Judging a run — three rules, each learned by getting it wrong:**
1. **Wait before judging.** A tiny file right after the tool exits is expected, not failure. Concluding failure early is the mirror of killing it early and costs the same.
2. **Only a size that has STOPPED GROWING is evidence.** Two consecutive reads at an identical etag. A single reading cannot tell "small and finished" from "large and half-written" — one screen read 14 KB and finished at 73 KB.
3. **Watch the etag, not the size,** when regenerating over an existing file. The old file is a perfectly convincing artifact at a believable size; only a changed etag proves a rewrite happened.

**Two distinct empty signatures, opposite causes:**
- **No file at all** → the watchdog or a kill destroyed it. Retry with a longer timeout.
- **A tiny file that never grows while the window is idle** → a genuine failed generation.

**One window, opened once, never killed between screens.** Never `stop`/`pkill`/`--quit` between runs: it aborts the previous screen's generation and leaves tab state that makes the next run fail. A batch driver with cleanup between iterations produces N empty files and reports N successes.

**Record sibling etags before every run.** `--project` inherits the last-viewed file and has silently rewritten a finished design. The `Create ONLY` line is the defence; unchanged sibling etags afterwards are the proof.

**The human watching the window beats any polling you can do.** If they say it is working, believe them over your own file-state inference.

## Design system vs product pack — precedence (2026-08-22)

When a house design system and a product pack disagree, they are disagreeing about two different things. Separate them:

> **The design system wins on STYLE. The product pack wins on MEANING.**

Take the system's colour *values*, type, spacing, components and motion. Take the pack's *semantics* for what those values mean in this product. Worked example: a house system used red for below-benchmark, pending and error; the product reserved red for issues needing action. Resolution — the system's red value, the pack's red meaning, and both edges written into every prompt (*waiting is not an issue; being old is not an issue*), because those two edges are where a generated screen actually goes wrong.

State the override in the prompt itself. A precedence rule that lives only in a doctrine file does not reach the generator.

## Related

- `/manufacture` (assemble mode — the build half that consumes this pack)
- `~/.claude/rules/design-discipline.md` §8 (end-first) + §9 (manufacturing)
- `~/.claude/rules/code-minimalism.md` (YAGNI ladder) · `/engineering` (Ousterhout deep modules)
- `frontend-taste` (optional, not shipped in this kit; Design Read + dials + anti-slop — **before** auteur on UI builds)
- your brand kit skill, if any (palette + **self-contained** logos in its `assets/`; vendor into `design/brand/`)
- `auteur` (UI packs — Phase 0 only; prompts embed TASTE-BRIEF + brand block; packs vendored to `design/`)
- `product-walk` skill: `references/walk.md` (step 3d: the two walks, the second read, the eight counts, the twelve lessons) · `references/principles.md` (the principles every product is written by) · `references/cases.md` (three test cases)
- `hooks/manuf-pack-validate.sh` (G-guard: design/ vendored · data_contract · no dummy CODE tokens)
- `manuf-design-qa` (plan gaps — HARD before pack handoff / assemble)
- `manuf-qa` (build/runtime — HARD before merge / deploy)
- `hooks/manuf-pack-validate.sh` also performs the `spec.md` heading check
- `hooks/manuf-pack-validate.sh` (the executor-proof G-guard)
