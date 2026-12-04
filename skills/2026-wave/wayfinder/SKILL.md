---
name: wayfinder
description: Plan and track a large investigation that spans more than one agent session — as a durable, resumable map of investigation tickets (threads that are open / explored / dead-ended / reopened) rather than a single linear /research pass. Use when the user says '/wayfinder', 'map this investigation', 'this is bigger than one session', 'track these open threads', 'what have we ruled out', 'resume the investigation', or when a debugging / research / audit effort has more open questions than one context window can hold. Distinct from /research (single bounded investigation) and /park+wrap-up (session continuity) — wayfinder holds the investigation GRAPH state across sessions. Stolen-mechanism from mattpocock/skills, adapted for a notes-based workflow.
pillar: effectiveness
---


# /wayfinder — Cross-session investigation map

Steal-mechanism from `mattpocock/skills` (2026-07-06 steal-ladder). Their insight: work bigger than one agent session should live as an explicit **investigation-ticket graph** — each thread carries a state (open / exploring / blocked / dead-end / resolved) and an evidence trail — not as a linear research doc that loses "what did we already rule out" on every context reset.

## When to invoke

- A bug hunt / research / audit generates more open questions than one session can close.
- You keep re-deriving "wait, did we already check X?" across sessions.
- The user says the effort is multi-day or multi-agent.

**Do NOT use for:** a single bounded question (use `/research`), or plain session handoff with no branching threads (use `/park`).

## The mechanism

An investigation = a set of **threads**. Each thread is one testable question. Threads have state and an evidence trail. The map is the durable memory; sessions come and go.

Thread states:
- `open` — identified, not yet investigated
- `exploring` — actively being worked
- `blocked` — needs an external input / decision
- `dead-end` — investigated, ruled out (KEEP IT — ruling-out is the point)
- `resolved` — answered, with evidence

## Procedure

1. **Load prior state first (Truth pillar).** Search your notes (or the project's investigation folder) for the investigation slug before starting. If a prior wayfinder map exists, resume it — never restart from scratch.
2. **Frame the root question** in one line. If vague, ask ONE clarifying question, then proceed.
3. **Enumerate threads** as testable questions (not tasks). Each gets an id `t1..tN`, a state, and a one-line hypothesis.
4. **Work threads** — for each `exploring` thread, gather evidence (tools, delegate where self-contained). Update state. A resolved thread may SPAWN new open threads.
5. **Persist the map** every session end:
   - Code investigation → a note in the project's docs folder, e.g. `docs/<slug>-investigation.md`.
   - Non-code investigation → a note in your personal notes folder, e.g. `notes/<slug>-investigation.md`.
   - Save a one-paragraph state summary to your notes so a cleared session can find it.
6. **Loop until dry** — investigation is done when every thread is `resolved` or `dead-end` and no `open` remains, OR the user calls it.

## Map format (the durable artifact)

```markdown
# Investigation: <root question>
**Status**: <N resolved / M dead-end / K open> · updated YYYY-MM-DD

## Threads
- [t1] `resolved` — <question> → <answer> (evidence: <ref>)
- [t2] `dead-end` — <question> → ruled out because <reason> (evidence: <ref>)
- [t3] `exploring` — <question> → <current hypothesis>
- [t4] `blocked` — <question> → waiting on <external>
- [t5] `open` — <question>

## Evidence trail
- YYYY-MM-DD — <finding> (source: <file / [chunk:N] / tool>)
```

## Guards
- Keep `dead-end` threads forever — deleting them is how you re-investigate ruled-out paths next session.
- Every evidence line cites a source (Truth pillar). No source → mark `(unverified)`.
- Keep maps in one place per area: a code investigation's map lives with the code project, a non-code one in your notes. Never mix.

## Examples

**Scenario — flaky distill pipeline across sessions.** User: "the distill worker drops items sometimes, I've been chasing it for days." Wayfinder searches the notes, finds no prior map, frames root question "which stage silently drops items?", enumerates threads: [t1] adapter quarantine logic, [t2] landing-zone race, [t3] idempotency key collision, [t4] LLM batch shape failure. Session 1 marks t1 `dead-end` (adapters carry no quarantine logic — verified) and t4 `exploring`. Session 2 (fresh context) resumes the map, sees t1 already ruled out, doesn't re-check it, resolves t4 with a golden-fixture repro. Map persists the whole trail.

**Scenario — multi-day competitor teardown.** User: "map the investigation into how three rivals do onboarding." Threads = one per rival per surface; `blocked` threads wait on a login; `resolved` threads carry evidence links. The map is the deliverable.

## Troubleshooting

- **"It restarted from scratch."** Notes weren't searched at step 1, or the wrong folder was searched. Search the right place for the investigation type. Verify the slug matches the prior map's filename.
- **"The map has 20 open threads and no progress."** You're enumerating tasks, not testable questions. Collapse to the 3-5 questions that actually branch the investigation; the rest are sub-steps inside a thread.
- **"A dead-end thread keeps reappearing."** You deleted it instead of marking `dead-end`. Never delete — the ruled-out record is the value.
- **Cross-vault leak** — a code map landed in the personal notes folder (or vice versa). Move it to the correct place.

## Related
- `/research` — single bounded investigation (a wayfinder thread often spawns a `/research` run)
- `/park` + `wrap-up` — session continuity (wayfinder is investigation-graph continuity)
- `investigate` skill — the per-bug hypothesis-graph method a single thread uses
