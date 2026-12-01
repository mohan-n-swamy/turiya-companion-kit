---
name: wizard
description: Generate an interactive bash wizard that walks a human step-by-step through a manual procedure — a third-party setup, a one-off migration, a deploy runbook, an A→B state transition — with a confirmation prompt at each step, conditional skips, and re-runnable idempotency. Use when the user says '/wizard', 'make a wizard for this', 'turn this runbook into a script', 'walk me through X interactively', 'script this manual procedure', or when a multi-step manual process needs a guided, resumable, human-in-the-loop bash driver. The output is a bash script (read/confirm per step, safe to re-run, handles interrupts), NOT an autonomous agent — the human stays in control at every gate. Stolen-mechanism from mattpocock/skills, adapted to Mohan's rig conventions.
pillar: effectiveness
---

> **BOUND BY THE COMMUNICATION DOCTRINE — `~/.agents/communication-doctrine.md`. Read it before applying anything below.**
> **P** give this reader the answer first, then the depth · **C1** one idea, then a period · **C2** simple words when they are exact; do not decorate · **C3** literal first, parallel only if exact · **C4** pieces and order, do not build the picture · **C5** end on the last thing they need · **C6** write, then pass through the canons, then produce.
> The rules are stated ONCE, in the doctrine. This skill cites the IDs and must not restate them. Writing to the world only. Session replies stay caveman. Any rule below that cannot serve P is decoration — drop it for that case and say so.

# /wizard — Generate an interactive bash runbook wizard

Steal-mechanism from `mattpocock/skills` (2026-07-06 steal-ladder). Zero rig coverage before this. Turns a manual procedure (setup, migration, deploy, A→B transition) into a **re-runnable interactive bash script** that prompts + confirms at each step and can be safely interrupted and resumed. Pairs with `deploy-vgate` and the manufacturing gate for human-in-the-loop moments.

## When to invoke

- A manual procedure will be run more than once, or by more than one person.
- A one-off migration / setup needs a confirmation gate at each risky step.
- The user wants to "be walked through" something interactively rather than handed a wall of copy-paste commands.

**Do NOT use for:** fully-automatable pipelines (write a plain script or launchd job), or anything where a human gate at each step adds no safety.

## The mechanism

The wizard is a bash script where each step is: **describe → confirm → (optionally) run → verify → record**. Key properties:

1. **Human-in-the-loop per step** — nothing risky runs without an explicit `y`. This is the whole point; do not auto-run destructive steps.
2. **Idempotent + resumable** — each step first checks the real world (a file, a grep, a command exit-code) and skips only if that check succeeds. The state file is only a cache, never proof that a step is done. Re-running the wizard after an interrupt continues where it stopped.
3. **Conditional branches** — steps can be `[OPTIONAL]` (ask, default no) or `[CONDITIONAL: <check>]` (auto-skip when the check passes).
4. **No hidden state** — progress is visible; a `--status` flag prints which steps are done.

## Procedure

1. **Read the procedure** the user provides (markdown steps, a runbook, or dictated). Number the steps.
2. **Classify each step**: mandatory / optional / conditional; and safe-auto vs must-confirm (destructive, outward-facing, or irreversible → always confirm).
3. **Write the idempotency check per step** — how does the script know this step is already done? (expected file content, required env var set, installed command succeeds). A state-file marker is not a done check.
4. **Emit the bash script** using the skeleton below. Every destructive step gets a confirm gate + an idempotency guard.
5. **Do NOT run it.** The wizard is for the human to run. Hand it over, tell them `bash <script>` to start, `bash <script> --status` to check progress.

## Skeleton (the generated script shape)

```bash
#!/usr/bin/env bash
set -euo pipefail
STATE="${TMPDIR:-/tmp}/wizard-<slug>.state"; touch "$STATE"
mark() { grep -qxF "$1" "$STATE" || echo "$1" >> "$STATE"; }
confirm() { read -rp "$1 [y/N] " a; [[ "$a" == [yY] ]]; }
done_s1() { command -v X >/dev/null 2>&1; }
done_s2() { [[ -f ~/.config/x.conf ]]; }

step() { # step <id> <description>; done_<id> always checks the world
  local id="$1" desc="$2"
  if "done_$id"; then mark "$id"; echo "✓ $id — $desc (already done)"; return 1; fi
  echo; echo "▸ $id — $desc"; return 0
}

if [[ "${1:-}" == "--status" ]]; then
  for id in s1 s2; do
    if "done_$id"; then echo "$id: done"; else echo "$id: pending"; fi
  done
  exit 0
fi

if step s1 "Install dependency X"; then
  if confirm "Run: brew install X ?"; then
    brew install X
    done_s1 || { echo "s1 verification failed" >&2; exit 1; }
    mark s1
  fi
fi

if step s2 "[CONDITIONAL] Create config if missing"; then
  if confirm "Write ~/.config/x.conf ?"; then
    write_config
    done_s2 || { echo "s2 verification failed" >&2; exit 1; }
    mark s2
  fi
fi

if done_s1 && done_s2; then echo "Wizard complete."
else echo "Steps remain pending. Re-run to continue."; fi
```

## Guards
- **Never auto-run destructive/outward-facing steps** (rm, DROP, force-push, prod deploy, send). Confirm gate is mandatory. This matches the rig's irreversible-action rule.
- **Every step is idempotent** — a re-run must not double-apply. Every step needs a real done check against the world. If none can be written, leave that step unimplemented with a comment explaining why; never substitute the state file.
- **The skill emits, the human runs.** Do not execute the generated wizard yourself unless the user explicitly asks and it's non-destructive.
- No secrets baked into the script — read them at runtime or reference a secret manager.

## Examples

**Scenario — new-tool setup.** User pastes a 6-step "install and configure Foo" README. `/wizard` emits `wizard-foo-setup.sh`: step 1 checks `command -v foo` before installing; step 3 checks the config file exists before writing; the API-key step reads from stdin, never hardcoded. User runs it, answers `y` per step, ctrl-C's after step 3, re-runs, and it resumes at step 4.

**Scenario — one-off DB migration.** A risky A→B data move. `/wizard` gates the destructive `UPDATE` behind a confirm + a pre-count / post-count verification printed to the user, and queries the resulting database state before each run so a re-run won't re-apply it. A state-file marker only caches progress.

## Troubleshooting

- **"It re-ran a step that was already done."** The idempotency check for that step is wrong or missing. Each step needs a real "done?" predicate (file/grep/exit-code), not just the state file.
- **"It ran something destructive without asking."** A must-confirm step was misclassified as safe-auto. Every rm/DROP/push/deploy/send is must-confirm — no exceptions.
- **"The wizard hangs."** A `read` prompt is waiting on stdin in a non-interactive context. Wizards are for interactive human runs; don't invoke them from launchd/cron.
- **"I lost my progress."** State lives in `$TMPDIR/wizard-<slug>.state`; if `$TMPDIR` was cleared, the cache is gone. Real done checks recover progress from the world; stale cache entries never skip a pending step.

## Related
- `deploy-vgate` / manufacturing gate — the human-in-the-loop gates a deploy wizard should honor
- `/manufacture` — for building a change; `/wizard` is for guiding a human through a manual one
- `/to-issues` — decompose settled work; `/wizard` guides a procedure that must stay manual
