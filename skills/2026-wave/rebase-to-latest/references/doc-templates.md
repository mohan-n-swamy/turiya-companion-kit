# Canonical-5 doc specs (Phase 3)

Each doc opens with:
`> **Snapshot:** local <head> · vps <head|unchecked> · <versions> · generated <ISO> · first-hand verified this run.`

## 1. PR-FAQ.md
Working-backwards. BLUF what it is (2 sentences), problem, who for, 8–12 real stakeholder FAQs
(replaces what? accuracy? cost? NOT done? how to run? how to deploy?). Product framing; cite commits/tests
where claims need proof.

## 2. EXPLAINER.md
Non-technical walkthrough with mermaid (`flowchart` main pipeline, `sequenceDiagram` message flow).
The doc you'd hand a CEO; jargon gets a one-line gloss. No code.

## 3. HANDOVER.md — the recreate-from-scratch doc
MUST answer all 9, each with `file:line`/command evidence or an explicit `[GAP]`:
1. runtime + versions
2. env var NAMES (never values) + where set
3. external services + auth method
4. data stores + schema location
5. deploy target + exact command
6. cron/scheduled jobs
7. secrets location
8. domains/DNS/ports
9. how to verify it works (health, tests, served==built)

Close with **Handover score: N/9** + the `[GAP]` list.
Also: components table (file → responsibility), data flow, business rules table, commands
(dev/build/test/verify/deploy), gotchas, open decisions.

## 4. CHANGELOG.md
Git log grouped by version bump; last ~15 commits (sha + 1 line); then the component & external-service
reference index (path → job; service → endpoint → auth).

## 5. CAPABILITIES.md — canonical use-case inventory
One row per built capability, from the Phase-1 use-case sweep:

`| # | Slug | Use case (what the user can do) | Trigger | Entry point (file:line) | Status | Evidence |`

- **Slug**: stable kebab-case (e.g. `slot-availability-check`, `whatsapp-intent-routing`) — dedup key for
  the global registry (see registry-schema.md).
- **Status** ∈ live / behind-flag / deprecated / dead-code.
- **Evidence** = the tool call that proved it this run (route registered, handler reachable, test exists,
  live probe).
- Group by domain if >20 rows.

This doc IS the canonical answer to "what does this project do". Future feature work, regression checks,
and handovers diff against it. A capability not in this table is not a supported capability.
