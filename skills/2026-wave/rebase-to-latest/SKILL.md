---
name: rebase-to-latest
pillar: truth
description: |
  WHAT: Rebase a project's (or folder's) entire knowledge surface — docs, wiki page, memory files, Open Brain
  index — to the current machine-verified repo state, and quarantine redundant local artifacts (dead scripts,
  obsolete summaries, duplicate docs). First-hand only: every surviving claim is re-verified by a tool call
  in the session. Ends with a handover-completeness score: could a stranger rebuild this project from the docs?
  Provider-agnostic: runs under Claude, Codex, Grok, or Kimi sessions; self-contained sub-tasks route through
  the brain-router worker role.
  Use when docs/wiki/OB have drifted from code, before handing a project over, or when a folder has accreted
  stale/duplicate knowledge. Triggers: "rebase docs to latest", "rebase knowledge for X", "refresh all docs
  for X", "clean the doc surface for X", "rebuild the wiki for X", "make X handover-ready".
  SKIP WHEN: trivial one-file edit, or the target is not a project/folder with a knowledge surface.
---

> **BOUND BY THE COMMUNICATION DOCTRINE — `~/.agents/communication-doctrine.md`. Read it before applying anything below.**
> **P** give this reader the answer first, then the depth · **C1** one idea, then a period · **C2** simple words when they are exact; do not decorate · **C3** literal first, parallel only if exact · **C4** pieces and order, do not build the picture · **C5** end on the last thing they need · **C6** write, then pass through the canons, then produce.
> The rules are stated ONCE, in the doctrine. This skill cites the IDs and must not restate them. Writing to the world only. Session replies stay caveman. Any rule below that cannot serve P is decoration — drop it for that case and say so.

# rebase-to-latest — rebase a project's knowledge surface to machine truth

> Docs, wiki pages, memory files, and OB chunks drift from code. Stale HEADs, superseded versions, and
> long-fixed "known issues" poison later sessions. This skill rebuilds the knowledge surface to ONE
> machine-verified snapshot, quarantines what contradicts it, and scores whether a stranger could recreate
> the project from what remains.

## Doctrine this skill obeys (do not re-derive)

- **Wiki page = STATE** (system of record). **OB = rebuildable INDEX** (locate + Latest card, ≤5 chunks).
  **`## Path` on-page ledger = history.** Therefore: this skill REWRITES the wiki page; OB self-corrects via
  the nightly compaction chain. Hand-editing OB chunk-by-chunk is the wrong layer — only cap-limited
  `mark_chunk stale` on chunks that flatly CONTRADICT the snapshot (see Phase 4).
- **First-hand only.** CLAUDE.md, prior wiki pages, memory files, OB chunks are HINTS about where to look —
  never the source of a claim you write. Cannot re-verify with a tool call this session → mark `[unverified]`
  or omit.
- **Quarantine, never rm.** Nothing is hard-deleted by this skill. Stale artifacts move to
  `<folder>/.rebase-quarantine/<ISO-date>/` (paths preserved) with a generated `RESTORE.sh`. The user
  hard-deletes quarantine later, by hand, after living with the result.

## Invocation + args

- **Target:** project folder (resolve natural-language `<folder>` → absolute path; default = cwd). If the
  target matches an entry in `$engineering_hub/projects.yaml`, use its `repo_path` + `wiki_page` fields.
- **Flags:**
  - `--dry-run` — Phases 0–2 only; emit the manifest, zero writes. **Default for any folder not rebased before**
    (no `docs/.rebase-snapshot.json` present → treat as `--dry-run` unless the user explicitly says otherwise).
  - `--vps <host>` — read-only ssh checks against live deployment (default OFF).
  - `--no-code-prune` — skip the local-cruft phase (docs/wiki/memory only).
- Args come from the invocation body, not `$1`. Target absent/ambiguous → ask for the absolute path before
  proceeding.

## Provider-agnostic execution

- The skill uses only: shell (git/grep/ls/curl/ssh), file read/write, and OB access. Any provider session
  (Claude, Codex, Grok, Kimi) can run it.
- **Delegation:** self-contained sub-tasks (Phase 1 recon reports, Phase 3 doc drafting from a merged map)
  SHOULD route through one brain-router worker call (`mcp__brain-router__delegate`, `role="worker"`,
  `mode="agentic"`, absolute `cwd`) per the delegate skill. Router owns the provider cascade; advance only on
  quota exhaustion. Treat delegated answers as untrusted: grep-verify any "X exists at file:line" claim
  before writing it into a doc.
- **OB access fallback ladder:** MCP `search_chunks`/`mark_chunk` → `ob query` CLI → local
  `vault-semsearch.py` → grep. If a rung is down, say so in the receipt; never silently skip the OB step.
- Keep-native: anything needing THIS session's context, multi-step tool loops, or destructive file moves
  stays in the orchestrating session.

---

## Phase 0 — Snapshot + safety net

Pin everything to one snapshot, gathered by tool calls THIS session.

1. **Safety tag first:** `git -C <folder> tag rebase-pre-<YYYYMMDD-HHMM>` (if repo).
   If `git status -s` shows uncommitted changes **inside `docs/`**, STOP and ask: commit/stash first, or
   proceed knowing quarantine is the only net for untracked files. Never proceed silently on a dirty docs/.
2. Record: `git rev-parse --short HEAD` · `--abbrev-ref HEAD` · `status -s` (clean bool) · last-commit date.
3. Version markers — whichever exist: `package.json`, `src/extension/manifest.json`, `pyproject.toml`,
   top `CHANGELOG.md` entry.
4. If `--vps <host>`: read-only ssh — container list + status, vps repo HEAD, health probe (find the route in
   source first; use the HOST port), `curl -s -o /dev/null -w "%{http_code}"` per public surface. Host
   unknown or auth uncertain → STOP and ask. ssh fails → `vps.checked=false`, never fabricate.
5. Write `<folder>/docs/.rebase-snapshot.json`:
   ```json
   {
     "generatedAt": "<ISO from `date -u`>",
     "local": { "head": "…", "branch": "…", "clean": true, "lastCommit": "…", "versions": { } },
     "vps": { "checked": false }
   }
   ```
   **This file is EXEMPT from every prune rule** (it is the marker the next run diffs against), alongside
   non-doc dirs (`screenshots/`, `decisions/`, `assets/`), `STATUS.md`, and `.rebase-quarantine/`.

> V-gate: every snapshot field came from a tool call this session, or is marked `checked:false`.

---

## Phase 1 — First-hand recon (3 parallel workers)

Fan out 3 recon tasks in ONE dispatch (subagents, or brain-router worker calls for the self-contained ones).
Each returns a structured map citing `file:line`. They read SOURCE, not doc summaries. Adapt the split to the
project's actual shape (discover shape from the file tree first — do NOT assume extension/server/matching
architecture):

- **A — runtime + logic:** entrypoints, every route/command/job (path+handler `file:line`), external service
  clients (base URL + auth method), core pipeline/business rules in code, data stores + schema locations.
  **Plus the use-case sweep:** every user-facing capability the code implements — for each: what a user can
  do, the trigger (command/route/message/cron), the entry point `file:line`, and status (live / behind flag /
  dead code). Enumerate from code (routes, command handlers, intent lists, cron jobs), not from docs.
- **B — ops + interfaces:** build/test/deploy commands and scripts, env var NAMES consumed (grep
  `process.env`/`os.environ`/`ENV[`), cron/launchd/CI jobs, deploy target + verify path, UIs/clients.
- **C — knowledge inventory:** every `docs/*` file (1-line purpose + any HEAD/version/date marker it carries),
  `specs/`, root-level stray scripts/summaries, the project's wiki page + wikilinks into it, memory files
  mentioning it, and an OB sweep (`search_chunks`, project name, limit ≤5, card-first) — chunk_id + the
  HEAD/version/date each cites. Also flag candidate local cruft: scripts not referenced by any
  package.json/Makefile/cron/doc, `*-old`/`*-backup`/`debug-*` files, duplicate docs.

Verify before trusting: any recon claim that will become a doc sentence or a quarantine entry gets one direct
grep/read in the orchestrating session.

---


> **Progressive load (2026-11-28):** Detailed procedures, edge cases, and templates moved to [`references/detailed-guide.md`](references/detailed-guide.md) — **Read `references/detailed-guide.md` before executing the steps below.**
