<!-- rigor: small -->
# Detailed Reference (Progressive Disclosure)

## Phase 2 — Diff → manifest (the single confirmation gate)

Classify every artifact from Agent C against the Phase-0 snapshot. **Two distinct verdicts — never conflate:**

- **OUTDATED-STAMP** — content still true, only its HEAD/version/date header is behind. Action: REWRITE
  (restamp), cheap.
- **CONTRADICTED** — a claim the current code disproves (e.g. "9 unfixed regressions" with the suite now
  green). Action: REWRITE content, or QUARANTINE if superseded wholesale.

Rules:
- Older stamp alone ≠ delete. Contradiction, supersession, or the canonical-5 rule is what quarantines.
- **Canonical-4 rule:** after this run, `docs/` contains ONLY the 5 generated docs + the Phase-0 exempt list.
  Every other `docs/*` file → QUARANTINE.
- **Local cruft** (unless `--no-code-prune`): a file goes in the manifest ONLY with evidence: zero references
  from code/config/cron/docs (`grep -r` its basename, show the 0-hit), or a live duplicate shown side-by-side.
  "Looks unused" is not evidence.
- Intentionally historical pages (deprecation notes, `## Path` ledgers, decisions/) → KEEP with reason.
- OB: chunks whose live-state claims CONTRADICT the snapshot → list for stale-mark, **cap 10 per run**; more
  than 10 → report the overflow, let compaction chain + wiki rewrite handle the rest.

Emit:
```
QUARANTINE: <path> — evidence (0-hit grep / superseded-by / canonical-5)
REWRITE:    <path or wiki page> — OUTDATED-STAMP | CONTRADICTED: <what changes>
INDEX-STALE:   <entry id> — contradicted claim + correction (≤10)
KEEP:       <path> — why
```

**Present manifest → ONE confirmation → then Phases 3–4. No confirmation, no mutation. `--dry-run` stops here.**

---

## Phase 3 — Generate the canonical 5

Write to `<folder>/docs/`. **Full per-doc specs: `references/doc-templates.md` — read it before drafting.**
Each doc opens with the snapshot stamp line. The 5:

1. **`PR-FAQ.md`** — working-backwards product framing, 8–12 real stakeholder FAQs.
2. **`EXPLAINER.md`** — non-technical walkthrough with mermaid diagrams; CEO-grade.
3. **`HANDOVER.md`** — recreate-from-scratch doc; MUST answer the 9 questions with evidence or `[GAP]`;
   closes with **Handover score: N/9**.
4. **`CHANGELOG.md`** — version-grouped git trail + component/service reference index.
5. **`CAPABILITIES.md`** — **canonical use-case inventory**: one row per built capability (stable kebab-case
   slug, trigger, entry `file:line`, live/flag/deprecated/dead status, this-run evidence). A capability not
   in this table is not a supported capability. Slug = dedup key for the global registry.

Drafting the prose from the merged Phase-1 map is self-contained → eligible for one worker-role delegate call;
the orchestrator verifies citations before writing to disk.

---

## Phase 4 — Execute manifest (post-confirmation)

- **Quarantine:** `mkdir -p .rebase-quarantine/<date>/` → `git mv` (or `mv` for untracked) each QUARANTINE
  path, preserving relative structure → write `RESTORE.sh` (one `mv` per line, back to origin).
- **Wiki (STATE):** rewrite the project's code-workshop wiki page to the snapshot (HEAD, versions, status,
  gotchas), refresh its `## Latest` card, append a `## Path` entry ("rebased to <head>, <date>"), update
  `wiki/index.md` line, remove wikilinks to quarantined docs. References into other notes vaults: REPORT paths only — never edit
  a peer vault from here.
- **Notes index:** mark stale (with reason) the confirmed stale entries (≤10). No re-capture spree —
  the rewritten wiki page is the state; the ingest/compaction chain rebuilds the index.
- **Global registry merge:** upsert this project's rows into `$CODE_WORKSHOP/wiki/capability-registry.md`
  (create if absent). **Schema + merge rules: `references/registry-schema.md` — read it before merging.**
  Three dedup-keyed sections, each with a *Used in* column: **Capabilities** (by slug; same slug elsewhere →
  append project + mark one impl canonical), **External services** (with *Key held?* yes/no — proven by key
  NAME in code, never by value), **Keys/env vars** (names only, NEVER values; personal-vs-work flag;
  shared-key blast-radius flag). Upsert this project's rows only; never touch other projects' rows.
- **Memory:** update `feedback_*`/`project_*` files citing dead HEADs/versions; refresh their MEMORY.md lines;
  quarantine-list flat-wrong ones for the user rather than deleting.
- **Dangling-ref V-gate:** grep docs/ + wiki for every quarantined basename → must be 0 hits.

---

## Phase 5 — Receipt (BLUF)

- Snapshot (local/vps HEADs, versions, clean/dirty, safety tag name).
- **Handover score N/9** + gaps.
- Generated 5 (paths + stamps) · Quarantined (count + `RESTORE.sh` path) · Wiki page + index entry ids staled ·
  memory files touched.
- Checks run: `ls docs/` (canonical 5 + exempt only) · dangling-ref grep = 0 · OB re-query (limit 5) shows no
  live-state chunk contradicting snapshot · `git tag` shows the safety tag.
- Coverage honesty: which OB ladder rung served, anything unchecked.
- Remaining risks + single next action. Refresh `STATUS.md` if the project keeps one.
- Committing is the user's call; suggest: `git add -A && git commit -m "rebase knowledge surface to <head>"`.

**G-guard (drift detector, not honor-system):** after a successful run, offer once to register the project in
the nightly wiki-auto-ingest prompt's staleness check: `docs/.rebase-snapshot.json` `local.head` vs current
`git rev-parse --short HEAD`; drifted > 30 days or > 20 commits → flag in the ingest log. The skill only fixes
state; the guard is what notices drift returning.

## Failure modes

- **ssh denied / host unknown** → `vps.checked=false`; docs say "VPS not verified this run".
- **OB down** → descend the fallback ladder; name the rung used in the receipt.
- **Doc with no version marker** → canonical-5 rule decides (quarantine, not "looks old").
- **Recon worker overclaims** → orchestrator grep-verify caught it; if a false claim reached a doc, fix + note.
- **Dirty docs/ tree** → stopped at Phase 0 by design.
- **No confirmation** → stopped at Phase 2; zero mutations.

## Guardrails

- ONE confirmation gate (Phase 2). No piecemeal approvals, no mutation before it.
- Quarantine + safety tag + RESTORE.sh = every action reversible this run.
- Never quarantine a file you didn't inspect (or 0-hit-grep) this session.
- 5-doc shape is the contract. A 6th doc = surface as a decision, don't add on a whim.
- OB stale-marks capped at 10/run; wiki is the state, OB heals from it.
- Cost gate: full run ≈ 3 recon workers + doc gen. Emit `[COST: …]` before Phase 1 on large repos; recon +
  drafting are delegate-eligible to spend external quota, not orchestrator quota.

## Examples

**1 — "rebase knowledge for agent-copilot"** (previously rebased; snapshot exists → real run)
Phase 0 tags `rebase-pre-20260729-1430`, snapshots HEAD `1b61df1`, ext `5.0.28`. Phase 1 → 3 workers via
brain-router. Phase 2 manifest: 18 QUARANTINE (old release notes, `debug-match.js` 0-hit grep shown),
6 REWRITE (2 CONTRADICTED, 4 OUTDATED-STAMP), 3 INDEX-STALE, 5 KEEP. Confirm. Phase 3 writes the 5;
CAPABILITIES.md lists 23 use cases (21 live, 2 dead-code → also quarantine candidates); HANDOVER score 7/9
(`[GAP]` secrets location, DNS). Phase 4 executes; Phase 5 receipt + G-guard offer.

**2 — first time on unfamiliar folder: "rebase-to-latest ~/some-repo"**
No `.rebase-snapshot.json` → auto `--dry-run`. Manifest only, zero writes, user reviews.

## Troubleshooting

- **"Nothing was deleted"** → by design: quarantined, not deleted. Check `.rebase-quarantine/<date>/`.
  Or the Phase-2 confirmation was never given / dry-run auto-engaged (first run on the folder).
- **Same doc flagged every run** → its snapshot stamp isn't being written or Phase 0 missed the version
  marker it's diffed against; re-run Phase 0, confirm stamp matches `.rebase-snapshot.json`.
- **Restore one file** → `bash .rebase-quarantine/<date>/RESTORE.sh` (or copy the one `mv` line you need).
- **OB step "skipped"** → ladder rung down; receipt names which. Re-run OB step when watchdog shows green.
- **Delegate tool not callable** → deferred-tool registry is process-start; brain-router reconnected mid-session
  won't appear. Run in a fresh session, or keep recon native this run.
- **Handover score stuck < 9** → the `[GAP]`s are real missing knowledge (usually secrets location + DNS).
  Fixing them is project work, not doc work — that's the point of the score.
