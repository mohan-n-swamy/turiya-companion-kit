---
name: harness-stripping
pillar: efficiency
description: "Retire harness components that no longer earn their complexity — strip ONE at a time behind a flag, run a baseline eval, keep or kill by measured score/cost/latency delta. The retire-half of harness maintenance; the rig only accretes without it. SKIP safety/sandbox/cost-cap guards (they don't compensate for model weakness). Use when a model bump lands (Opus/Fable version change), a component's justification is folklore, cost/latency is climbing from redundant layers, or skills-audit/config-audit flagged something as low-signal. Triggers: \"/harness-stripping\", \"strip the harness\", \"what scaffolding is obsolete\", \"retire dead skills/hooks\", \"this rule/hook/skill still earning its keep?\"."
keep-coding-instructions: true
---

> **BOUND BY THE COMMUNICATION DOCTRINE — `~/.agents/communication-doctrine.md`. Read it before applying anything below.**
> **P** give this reader the answer first, then the depth · **C1** one idea, then a period · **C2** simple words when they are exact; do not decorate · **C3** literal first, parallel only if exact · **C4** pieces and order, do not build the picture · **C5** end on the last thing they need · **C6** write, then pass through the canons, then produce.
> The rules are stated ONCE, in the doctrine. This skill cites the IDs and must not restate them. Writing to the world only. Session replies stay caveman. Any rule below that cannot serve P is decoration — drop it for that case and say so.

# Harness Stripping

> Pillar: **efficiency** (DRY — kill duplicated/dead machinery) + **effectiveness** (a component that mis-fires on a now-capable model is *actively harmful*, not just idle). Enforces the boundary `restructure-over-patch` in reverse: sometimes the right move is *delete*, not add.

Every component in Mohan's rig — a skill, a hook, a rule, a launchd job, a prompt section, a brain-router tier — was added to compensate for a specific model failure or a specific gap. **Models improve; components don't retire themselves.** The scaffolding that saved you on prior-gen Frontier may be dead weight, or actively over-constraining, on Opus 5.5. The rig only accretes: 55 skills active + 137 archived, 50 launchd jobs, dozens of hooks and rules. `harness-taxonomy.md` re-audits *coverage* quarterly but never *measures-then-kills* a component. This skill is that missing retire-loop.

Stolen-doctrine note: pattern from `Archive228/loopkit` (`skills/harness-stripping`, steal-ladder 2026-07-11). Lifted the strip-one-measure-keep/kill loop; adapted the component inventory to Mohan's rig (skills/hooks/rules/launchd/router-tiers) and wired the eval substrate to PromptLab. The loopkit version assumes a generic coding-agent harness; this one names the actual surfaces.

## When to apply

- **A model bump just landed** (Opus/Fable/Sonnet version change) — the strongest trigger. Half the rig was tuned for the previous generation. Re-test the assumptions.
- A component's justification is folklore — "we added this because the model used to do X" — and nobody has checked whether it still does X.
- Cost or latency is climbing and you suspect redundant belt-and-suspenders layers (two hooks guarding the same thing, a skill that duplicates another).
- `skills-audit` / `config-audit` flagged something as low-signal and you want to prove it dead before deleting.

## When NOT to apply

- **Never strip safety, sandbox, or cost-cap guards.** `claim-vgate`, `manufacturing-gate`, `dep-gate`, `ob-vault-scope-gate`, permission gates — these don't compensate for model weakness, they enforce discipline that holds regardless of model capability. Leave them. Stripping them is how a load-bearing guard gets removed.
- A component with no repeatable eval to measure it against. Without a baseline, strip-and-measure is vibes — and vibes is exactly how load-bearing machinery gets deleted. Build the eval first (PromptLab) or don't strip.
- A trivial one-off. This is a deliberate measured loop, not a cleanup sweep.

## The eval substrate (prerequisite — do not skip)

Strip-and-measure needs a repeatable metric *before* you touch anything. Mohan's substrate:
- **PromptLab** (replay + eval + judge + mutations) — the canonical eval harness. Reuse an existing eval set if one covers the component's domain.
- If none exists: pick **20–60 representative tasks** for the component's surface (e.g. for a debug skill, 20 real bug-fix transcripts; for a brain-router tier, 30 delegated tasks). Record baseline **score, cost, wall-clock** before the first strip.
- Judge discipline: never judge with a contestant's own model family (`feedback_ab_eval_judge_discipline`). Use relative ranking where possible — easier and more stable than absolute scores.

## Procedure — strip ONE, measure, keep or kill

1. **Inventory the components.** List every distinct piece of scaffolding in the target surface. One row per component. Note the **failure mode each was added to prevent** (grep the component's own header/comment, or the memory/feedback file that birthed it). Surfaces:
   - `~/.claude/skills/*` — skills (active + candidates from the 137 archived)
   - `~/.claude/hooks/*` — hooks (EXCLUDING safety/sandbox/cost gates — see When NOT)
   - `~/.claude/rules/*` — rules (unscoped always-on vs path-scoped)
   - `~/Library/LaunchAgents/*.plist` — launchd jobs
   - brain-router tiers, prompt sections, structured-output enforcers, retry loops

2. **Rank by suspicion.** Top of the list: anything added before the last two model bumps · anything targeting a failure mode you haven't seen recently · anything whose original justification is now folklore · anything that duplicates another component's job.

3. **Pick the baseline eval** (see substrate above). Record baseline score/cost/latency from the *current* rig state.

4. **Strip exactly ONE component.** Only one. **Gate behind a flag or comment out — do NOT delete yet.** (Skills: rename dir with `.stripped` suffix so the loader skips it. Hooks: comment the settings.json entry. Rules: move out of the load path. Jobs: `launchctl unload`.) Re-run the eval.

5. **Compare against baseline:**
   - **Score within noise, cost/latency down** → dead weight. **Delete + archive** (move to `skills/archived/` etc., don't `rm`).
   - **Score drops measurably** → still earns its complexity. **Restore + note in the component's header WHAT failure mode returned** (so the next strip-pass doesn't re-litigate it).
   - **Score *improves*** → the component was *actively harmful* (over-constraining a now-capable model). **Delete + investigate why** — this is the highest-value find.

6. **Commit the delta as its own commit.** Never batch multiple strips into one change — you lose score attribution. Message names the component + the measured delta.

7. **Add the G-guard.** If you kept a component and noted its failure mode, that note IS a G-guard against re-stripping. If you killed one, add a line to `harness-taxonomy.md` (the coverage map) so the retirement is recorded — a future coverage-audit won't flag the now-absent component as a gap.

8. **Repeat for the next component** — re-establish baseline from the *new* rig state each round, not the original. Compounding strips have compounding effects.

## Anti-patterns

- **Stripping two components at once** — can't attribute the score movement. Halve the signal, double the confusion.
- **Skipping the eval "because it's obviously safe to remove"** — the rig accreted for reasons; some are still real. Measure. (This is Anti-DNA #phantom-gap in reverse: assuming absence-of-need without proof.)
- **Deleting instead of gating on the first pass** — you will want to A/B mid-review. Flag first, delete after the eval confirms.
- **Trusting anecdotes over the eval** — "feels leaner without it" is how load-bearing components get removed. If the eval doesn't show it, it isn't there.
- **Stripping a safety/cost/sandbox guard** — those aren't model-weakness compensation. Off-limits (see When NOT).
- **`rm` instead of archive** — Mohan's rig archives (137 skills already archived, not deleted). A stripped component may need to come back after the *next* model regresses on that surface.

## Examples

**Example — strip a suspected-obsolete hook after a model bump.**
Opus 5.5 → 4.8 landed. `force-tool-over-prose.sh` was added when Sonnet 5 ignored "JSON only" prompts (`feedback_force_tool_over_prose_instruction`). Question: does 4.8 still need the forced `tool_choice` nudge, or is it dead weight now?
1. **Inventory:** one row — `force-tool-over-prose.sh`, failure mode = "Sonnet 5 dead-ended 40% on structured output without forced tool_choice".
2. **Rank:** high suspicion — targets a model-generation-specific failure, model just bumped.
3. **Baseline:** PromptLab set of 30 structured-extraction transcripts. Record pass-rate + cost.
4. **Strip:** comment the hook's settings.json entry (not delete). Re-run the 30.
5. **Compare:**
   - Pass-rate holds at 100%, cost flat → 4.8 no longer needs the nudge. **Delete + archive the hook**, note "4.8 handles structured output natively" in taxonomy.
   - Pass-rate drops to 88% → 4.8 still regresses without it. **Restore**, add header note "still load-bearing as of Opus 5.5, re-test next bump".
6. **Commit** the delta alone: `chore(harness): strip force-tool-over-prose — Opus 5.5 no longer regresses (30/30 held)`.

**Counter-example — do NOT strip.** `claim-vgate.sh` fires on every "deployed/works/verified" claim. Tempting to call it noise (it false-flagged "shipped" this very session). **Off-limits** — it's a truth-discipline guard, not model-weakness compensation. A more-capable model is *more* fluent at plausible-but-unverified claims, not less. Leave it.

## Troubleshooting

- **Eval score is within noise but you "feel" the component matters.** The feeling is not evidence — but the eval set may not cover the component's real failure surface. Before restoring on vibes, add 10 tasks that specifically exercise what the component guards, re-run. If it still holds within noise, it's dead.
- **Score moved but you stripped two things.** You lost attribution. Restore both, strip one, re-run. No shortcut.
- **No repeatable eval exists for this surface.** Then you cannot strip it safely — building the eval IS the prerequisite work, not optional. Punt the strip until PromptLab (or a 20-task set) covers it.
- **A stripped component needs to come back after the next model regresses.** This is why you archive, never `rm`. Un-archive from `skills/archived/` (or re-enable the hook entry) and re-note its failure mode.

## Cadence (mechanism, not intention)

Right trigger is **event-based: a model bump**, not calendar. Optionally wire a launchd reminder that fires on detected model-version change (statusline already reads the model) → emits a "harness-stripping candidate list" to Brain Health. The skill *executes* the measured loop; a cron only *reminds*. Manual invocation any time a component's justification smells like folklore.

## Related

- `~/.claude/rules/harness-taxonomy.md` — the coverage MAP this skill's deletions update (coverage half; this is the retire half).
- `skills-audit` skill — flags low-quality skill *descriptions*; this skill retires whole *components* by measured impact. Different axis.
- `config-audit` skill — diagnoses LLM-call *failures*; complementary.
- `feedback_ab_eval_judge_discipline` — the judge rules the eval step must follow.
- Anti-DNA `restructure-over-patch` — sometimes the right restructure is *subtraction*.
