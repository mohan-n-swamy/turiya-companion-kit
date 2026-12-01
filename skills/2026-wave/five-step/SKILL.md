---
name: five-step
pillar: rigor
description: |
  Cut a process down with the 5-step algorithm, in strict order: question every requirement, delete, simplify, speed up, automate, then check against data. Returns a cut list, a rebuilt process and before/after proof. SKIP: retiring rig components one at a time with evals (harness-stripping); general lean/kaizen thinking (lenses operations); a fresh design with no existing process. Triggers: "/five-step", "5-step algorithm", "musk algorithm", "delete first", "cut this process", "this process is bloated", "simplify this workflow".
---

> **BOUND BY THE COMMUNICATION DOCTRINE — `~/.agents/communication-doctrine.md`.** Cite IDs, do not restate.

# /five-step — delete before you optimize

Source: prompt card "Musk-style 5-step algorithm prompt" by @0xPontiuz, screenshot 2026-11-18. Inspired by Elon Musk's publicly described algorithm; not written or endorsed by him, SpaceX, xAI or Anthropic.

## Inputs (ask only for what is missing and cannot be found)

PROCESS · GOAL · CONSTRAINTS · DATA · TOOLS · PERMISSIONS

## Principles

- Every requirement needs a named owner.
- Delete first; add back only if needed.
- Never automate a step that should not exist.
- Measure before and after, with units.
- If nothing was deleted, you cut too little.

## Steps — strict order, never skip ahead

1. **Question requirements → `requirements.md`.** List every requirement of PROCESS. For each: who asked, why, is it still true? No named person → rewrite or drop.
2. **Delete → `deleted.md`.** Remove every step, part or approval with no evidence behind it. Delete hard. Log each cut with its reason. If fewer than 10% of cuts need to be restored, you probably cut too little.
3. **Simplify → new process draft.** Only now optimize what survived. Merge steps, shorten hand-offs, drop duplicate checks. Never polish a step that should have been deleted in step 2.
4. **Speed up → timed version.** Find the slowest loop, shorten it, measure again. Speed comes after simplification, never before.
5. **Automate → `automation.md`.** Automate last. Script the exact work; keep models and humans for judgment (A1). List every automation with its check.
6. **Check → before/after report.** Check each claim against data. Label each PASS / FAIL / BLOCKED. Compare time, cost, steps, error rate. Do not invent numbers.

Restore any cut that breaks GOAL. Stop if a tool is missing; name the blocker.

## Permissions

One-way doors (deleting anything live, emailing, publishing, spending, private data) stop for Mohan under the two-way-doors edict. Everything else proceeds.

## Delivery

`requirements.md`, `deleted.md`, the rebuilt process, `automation.md`, and a before/after sheet — in the project folder (H1). Keep measured results separate from estimates.
