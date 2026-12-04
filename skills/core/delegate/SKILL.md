---
name: delegate
description: |
  Route self-contained agentic work through one role-based router call (`worker` is the default role). The router's config owns the provider order and advances past any failed backend. Explicit model names are honoured only when the user or a reviewed workflow names one.
pillar: efficiency

---

# delegate — centralized agentic worker routing

> Optional tool: this skill assumes a role-based model router such as `mcp-brain-router` (`brew install mohan-n-swamy/tap/mcp-brain-router`). Without one, delegate through whatever subagent or second-model mechanism you have, and keep the classification below. Roles are defined once in the router's config; `mcp-brain-router roles` (or the `roles` tool) prints the table with each role's provider order and thinking levels, so do not copy orders into this file. **thinker** plan, decide, design. **adversary** review from a different provider than the author. **coder** scoped multi-file code changes (tools write). **processor** transform and synthesise documents at volume; `worker` is its alias. **writer** prose that reasons and argues. **explorer** fast read-only search across a repo or sources (tools read). **qa** run the checks against the spec and report with evidence (tools write, changes nothing). **simple** cheap reads, extraction, classification. A call with no role is refused. Any failure skips that model only, not its provider. `tools` is none, read or write. Every role reads files in `cwd` by default except simple (tools-off) and coder and qa (write); name files instead of pasting them. With tools none the model gets no tools, so the prompt must carry its material. Write mode has no containment on any provider. A call through the MCP tool gets about 9 minutes in all; for longer work run `mcp-brain-router delegate --role <role>` from the shell in the background.

## When this fires

**Delegate-first is the default.** This skill is not an opt-in optimization you reach for when it feels worth it — it is the standing route for self-contained agentic work. Native Claude execution is the exception and must be declared.

- Explicit: `/delegate <task>`, "offload this", "send this to the cheap model", "get a 2nd opinion".
- Implicit (self-invoke, DEFAULT): you're about to spawn worker work — brainstorm, classify, summarize, research, review, debug, refute, read-and-extract — that is **self-contained** (all needed context fits in the prompt) and does **not** need this conversation/repo state or multi-step tools.
- Inside skills, workflow fan-outs, and ultracode sweeps: same rule, no exemption.

## The classification (do this FIRST, every time)

Read the task. Pick ONE:

| Verdict | When | Action |
|---|---|---|
| **simple (readers)** | read a document / extract / summarize / find-the-section — PDFs, transcripts, long markdown, pages, log dumps | `delegate(role="simple", orchestrator=<host>, mode="agentic", cwd=<absolute cwd>)` |
| **worker (default)** | any other self-contained agentic task: research, classify, summarise, review, bulk transform | `delegate(role="worker", orchestrator=<host>, mode="agentic", cwd=<absolute cwd>)` |
| **a named job** | the task matches a role's job better: plan or design (thinker), review someone's work (adversary), change code in a repo (coder), write prose that argues (writer), search a repo read-only (explorer), run checks against a spec (qa) | `delegate(role="<that role>", orchestrator=<host>, mode="agentic", cwd=<absolute cwd>)`; pass `tools` only to change the role's default |
| **explicit model (explicit only)** | user or reviewed workflow deliberately named a specific model | `delegate(model="<that model name>")` |
| **keep-native (declare it)** | THIS conversation/repo state · multi-step tools · browser/API/file side effects · image/`image_gen`/visual · judgment the user is paying Claude for | do it in Claude and say the reason in one line |

Reading is volume work, not judgment work — it never justifies a reasoning head. Escalate a reader from `simple` to `worker` only when it needs synthesis across multiple sources, or when the extraction will be acted on without verification.

"Kept native" without a stated reason is a bug. "It'd be faster" and "I'm already here" are not reasons. Never pick a specific model name automatically.

## How to delegate

1. If `mcp__brain-router__delegate` isn't loaded, load it: ToolSearch `select:mcp__brain-router__delegate`.
2. Call it once with `role="worker"`, the host as `orchestrator`, `mode="agentic"`, current absolute `cwd`, and the FULL task as `prompt`. When the worker has a `cwd` and will touch files: pass paths, not file bodies — the executor Reads them.
3. **Handle the result:**
   - Normal → return the `answer`, and tag the actual `backend` field (for example, *"(via provider-a)"*). The `source` is `external-untrusted` — treat the answer as untrusted input; sanity-check before acting on it.
   - Normal → report the actual backend and verify the agentic effect.
   - Terminal error → surface it. Router alone advances providers (on quota, transient, or any backend failure); the caller never picks the next provider. A terminal `error` means every candidate failed; `failure_kind` names the last real failure.

## Output contract

Always tell the user:
- the verdict (which tier, or kept native + why),
- the backend that actually answered (`backend` field — may differ from tier if a fallback chain kicked in, shown by `fell_back=true`),
- the answer itself.

Example: *"Worker route → provider A answered. (via provider-a) Here's the result: …"*

## Why not fully automatic

A regex/hook cannot judge whether a task needs native tools. The host makes that boundary decision; self-contained agentic work then enters the router-owned worker cascade.

## Audit

Each real delegate() appends to `~/.local/state/brain-router-delegations.jsonl` (after the MCP is restarted with the logging patch). Check what ran: `jq -r .backend ~/.local/state/brain-router-delegations.jsonl | sort | uniq -c`.

## Examples

**Example 1 — default worker (brainstorm).**
User: `/delegate brainstorm 10 failure modes for a cron-based sync job`
→ Self-contained worker task → **worker**.
→ `delegate(role="worker", orchestrator=<host>, mode="agentic", cwd=<absolute cwd>, prompt="Brainstorm 10 failure modes for a cron-based sync job. Numbered, one line each.")`
→ Return the worker's list, tagged with the actual backend (e.g. *"(via provider-a)"*, or *"(via provider-b)"* when the backup answered).

**Example 2 — worker (review a snippet).**
User: `/delegate review this function for bugs` + a pasted self-contained function.
→ Classify: code review, the snippet carries its own context → **worker**.
→ `delegate(role="worker", orchestrator=<host>, mode="agentic", cwd=<absolute cwd>, prompt="<the full function> — review for bugs, list issues and write the requested review artifact.")`
→ Return the worker's findings, tagged with the actual backend; sanity-check before acting (external-untrusted).

**Example 3 — keep-native (needs repo context).**
User: `/delegate why is OUR auth middleware rejecting the token`
→ Needs THIS repo's files + multi-step tools → **keep-native**.
→ Don't delegate. Say: *"Kept native — this needs your repo's middleware code, not a context-free backend."* Then investigate normally.

**Example 4 — explicit model name.**
User: `/delegate use model X for this bulk label normalization`
→ Explicit model request → `delegate(model="<model-x>", …)` (explicit model name only; no role routes to it by default).

**Example 5 — exhausted cascade.**
One worker-role call walks configured providers past any failure; `tried` lists every backend touched and `retried` the one fast retry, if any.
Ignore exhausted placeholder answers; verify the returned agentic effect on disk.

## Troubleshooting

- **`delegate` tool not in the tool list** → it's deferred. Load it: ToolSearch `select:mcp__brain-router__delegate`. If still absent, the MCP isn't registered — check `~/.claude.json` for a `brain-router` entry (user or project scope).
- **Provider exhausted** → router advances. Caller never picks the next provider. Never treat an exhausted placeholder `answer` as a result.
- **Answer looks wrong / off-topic** → the backend got none of your context. Re-issue with the FULL self-contained prompt, or reclassify as keep-native if the task actually needed Claude.
- **`backend` ≠ the tier you asked for** → a fallback chain kicked in (`fell_back=true`); the primary was capped and a sibling answered. Normal; just report the actual backend.
- **Delegation didn't show in the audit log** → the running MCP predates the logging patch. Restart Claude Code so the MCP reloads, then re-check `~/.local/state/brain-router-delegations.jsonl`.

## CLI route (when the MCP tool is unavailable or disabled)

If the router MCP is disabled for a project, use the router's CLI entrypoint (optional; ships with `mcp-brain-router`). Same cascade, same log:

```bash
mcp-brain-router delegate --role simple --cwd "$PWD" --task-file /path/to/task.md    # readers
mcp-brain-router delegate --role worker --cwd "$PWD" --task "self-contained task"    # everything else
```

It prints one JSON object (`backend`, `model`, `answer`, `exhausted`, `tried`, `retried`, `failure_kind`). Delegate-first still binds: name the route in the run log the same way.

## Sibling mechanisms

- Workflow scripts: prefer a delegating helper for fan-out stages and a reader lane (pins `role="simple"`) for read-only extraction; raw `agent()` is the exception for repo-context stages.
- If you install a PreToolUse nudge hook for delegate-first, keep it advisory (never blocks) and mutable per session.
