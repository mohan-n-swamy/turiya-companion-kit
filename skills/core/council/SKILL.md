---
name: council
pillar: effectiveness
description: |
  Five-advisor peer-review council for subjective decisions — Contrarian, First Principles, Expansionist, Outsider, Executor, then peer-review + chairman synthesis. Breaks single-judge sycophancy. SKIP: factual lookups; writing; summaries; simple yes/no; retros. Triggers: "/council", "council this", "pressure-test this", "war room this", "debate this", "five advisors".

---


# /council — five-advisor peer-review

> Single-judge bias is real. *"Ask Claude if your idea is good, you get a case for it. Ask if it's bad, you get a case against it."* The council fixes this with five advisors trained to disagree with each other and with you, then a peer-review pass before verdict.

> What the council is: it surfaces the *space* of perspectives usually weighed on a question of this shape — five lenses by base-rate, not one verdict. It expands what's considerable; the user judges what's right. The chairman's recommendation is the strongest *reading*, not the answer — the dissent log exists because the call is his. (The per-lens voice lives in `advisors/*.md`; the same frequency-discipline applies there.)

## When to use

| ✅ Council this | ❌ Don't council this |
|---|---|
| Pricing decisions | Factual lookups |
| Pivot or stay | Writing tasks |
| Copy critique | Summaries |
| Hire vs automate | Simple yes/no |
| Positioning angles | Research distillation |
| Strategy / OKR scope | Daily / weekly retros |

## The five advisors

| # | Lens | Advisor file |
|---|---|---|
| 01 | DOWNSIDE — hunt the fatal flaw | `advisors/contrarian.md` |
| 02 | REFRAME — strip assumptions | `advisors/first-principles.md` |
| 03 | UPSIDE — what if it works *better* | `advisors/expansionist.md` |
| 04 | FRESH EYES — zero-context catch | `advisors/outsider.md` |
| 05 | ACTION — fastest path to doing | `advisors/executor.md` |

## How to run

You will execute three layers — DO NOT collapse them:

### Layer 1 — Parallel advisor dispatch (two providers)

Five SEPARATE delegate calls in one message (for example via the optional mcp-brain-router tool, or any equivalent that can reach more than one model provider), one per lens. Never fold the five lenses into one call: one call is one provider and one voice. The router picks the backend; you never name it.

| Lens | `role` |
|---|---|
| contrarian, first-principles | `adversary` (never the caller's own provider) |
| expansionist, outsider, executor | `worker` (any available provider, then Claude) |

Each call: `orchestrator=<host>`, `mode="agentic"` (chat was removed), `cwd=<absolute cwd>`, and a self-contained `prompt` made of the user's full question, the text of `advisors/<lens>.md`, and "reply with the verdict only, ≤200 words, in the file's format". Write each reply to `<cwd>/.council-temp/<timestamp>/<lens>.md` with a first line `backend: <backend field of the result>`.

Gate before Layer 2: the five `backend` values must show at least two providers (each distinct provider counts as one). If not, re-run the offending lens once with the other role. If two providers still do not show, or the router is down, or a lens returns a terminal error, run the lens natively (a `general-purpose` Agent on Claude, the current session on Codex), mark it `backend: native-<host provider>`, and state in the chairman output that the two-provider requirement was not met. Do not retry further.

### Layer 2 — Peer-review pass (file handoff)

Once all 5 verdicts are written to `temp/`, dispatch ONE more `general-purpose` Agent:

- Reads all 5 advisor files via `cat temp/*.md`
- For each advisor, writes a refined verdict to `temp/<advisor>-revised.md` that updates based on the other 4 perspectives
- The instruction MUST emphasize: **refine, do not collapse to consensus.** If an advisor still disagrees, they sharpen — they do not fold.

### Layer 3 — Chairman synthesis

YOU (the orchestrator) read the 5 revised files via `cat temp/*-revised.md` and produce the final output: first five advisor sections (one heading per lens, each with its backend and revised verdict), then the chairman synthesis:

```markdown
## Council verdict

### Where they agree
- ...

### Where they clash (and the substance of the clash)
- ...

### Blind spots all 5 missed (your read)
- ...

### Recommendation
<one paragraph — opinionated, with reasoning>

### Dissent log
<verbatim one-sentence dissent from each advisor that didn't get incorporated>
```

## File handoff conventions

- Working dir: `<cwd>/.council-temp/<timestamp>/` (NOT polluting any other temp/)
- Filenames: `contrarian.md`, `first-principles.md`, `expansionist.md`, `outsider.md`, `executor.md`, then `*-revised.md` after peer-review
- Cleanup: after chairman synthesis, leave the temp/ in place so user can audit. Don't delete.

## Slash command variants

`/council` (default) · `/pressure-test` (lighter — skip peer-review pass) · `/war-room` (heavier — 2 peer-review rounds) · `/debate` (just contrarian + expansionist, skip the other 3) · `/steelman` (inverted — see below).

Dispatch contract (folded in from the retired council slash command, 2026-11-06):
1. Layer 1 — five separate `delegate` calls in one message (adversary for contrarian and first-principles, worker for the rest); each result is written to `<cwd>/.council-temp/<timestamp>/<lens>.md`. At least two providers must answer.
2. Layer 2 — one agent peer-reviews: reads all five, refines each into `<lens>-revised.md`. Refine, do not collapse to consensus.
3. Layer 3 — you write the chairman output: agree · clash · blind spots · recommendation · dissent log.
Variants: `/pressure-test` skips Layer 2 · `/war-room` runs two Layer 2 rounds · `/debate` runs Contrarian + Expansionist only · `/steelman` is the inversion below. Skip the council for factual lookups, writing, summaries, simple yes/no, retros, research distillation.

## /steelman — charitable inversion of the council

Council attacks YOUR idea. Steelman does the opposite: builds the strongest, most charitable case **for a position you reject**, so you stop being surprised by what smart people on the other side actually believe.

Input: the position you disagree with + your current view (one line each).

Reuse the machinery, reframed. Dispatch **2 advisors in parallel** (single message), each instructed to *genuinely advocate* the rejected position — no caveats, no counterarguments, argue as if they believe it:
- `first-principles.md` — reframed: "what fundamental truth is this position built on?"
- `expansionist.md` — reframed: "what's the strongest single argument a brilliant advocate would deliver?"

Each writes ≤200 words to `temp/steelman-<lens>.md`. NO peer-review pass (no adversarial layer — that defeats the purpose). YOU synthesize:

```markdown
## Steelman

### The core insight this position is built on
- ...

### The evidence that supports it most powerfully
- ...

### Where MY view is weakest (the blind spot this reveals)
- ...

### The strongest single argument (as a brilliant advocate would put it)
<one paragraph — committed, no hedging>
```

**Rules:** no counterarguments to the steelman (that's the user's job). Don't say "but I disagree." The goal is the user walking away thinking *"I can see why intelligent people believe this."* Cost: ~3 calls (2 advisors + chairman).

## What this skill is NOT

- Not a research tool. If the question is factual ("what does X mean") use a normal search.
- Not a brainstorm. If you need many ideas, use `office-hours`.
- Not an SOP. If you need a checklist, use the relevant stage skill.

## Layer 1.5 — external adversarial challenge

After Layer 1 and before peer review, call `mcp__brain-router__delegate(role="adversary", mode="agentic", cwd=<absolute cwd>, ...)`. Give it the full question plus one-line summaries of all five verdicts. Ask for the fatal flaw all five missed, ≤150 words, no praise. A Codex host performs the challenge in the current native session and never spawns nested Codex.

Write the returned answer to `.council-temp/<ts>/temp/external-challenge.md`. Include it in peer review alongside the five advisor files. The peer-review agent must address the challenge explicitly; disagreement is allowed, silent dismissal is not.

**Run in parallel with the delegate call** — call `mcp__tavily__tavily_research` with a query synthesized from the user's question: `"[decision topic] failure cases post-mortem lessons learned engineers regret"`. Write the synthesized findings (≤200 words) to `.council-temp/<ts>/temp/tavily-research.md`. Include in the peer-review agent's reading list.

If `mcp__tavily__tavily_research` unavailable: skip silently.

If brain-router is unavailable, keep the work native and state the missing external-model break; still run Tavily when available.

Audit: after the run, `tail -n 8 ~/.local/state/brain-router-delegations.jsonl` must show one line per advisor call with its `role` and `backend`.

## Cost note

~8 LLM calls per run (5 advisor delegate calls + external challenge + 1 peer-review + 1 chairman). Don't council factual questions — token waste.

## Related

- [[wiki/llm-council-5-advisor-skill]] — research note that spec'd this
- [[wiki/claude-skill-chaining-3-layer]] — the 3-layer pattern this implements
- `antifragile-advisor` — solo precursor (single advisor)
- `office-hours` — brainstorm mode (different shape)
- `plan-ceo-review`, `plan-eng-review`, `plan-design-review` — single-perspective reviews; could be folded as a sixth advisor for plan-mode questions
