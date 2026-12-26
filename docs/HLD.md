# High-Level Design (HLD) — Turiya Companion Kit — Production AI Skills & Harness Gates

The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, and `pdf-tools`).

## 1. System Topology

```mermaid
flowchart LR
    Discovery["product-walk · council"] --> Build["manufacture · ponytail"]
    Build --> Gates["hooks/ (careful · claim-vgate · dep-gate)"]
    Gates --> Ship["ship-verify · oss-publish"]
```

### The `turiya` front door

```mermaid
flowchart LR
    Cards["catalog/*.yaml"] --> List["turiya list · add · README table"]
    Cards --> Plan["plan: what would change"]
    Look["tools found + answers"] --> Plan
    Plan --> Preview["preview and yes"] --> Backup["~/.turiya: backups and record"] --> Write["write and merge"] --> Test["run the installed check"]
    Backup --> Undo["turiya undo · remove"]
```

Setup first works out every change in memory, so `--dry-run` and the preview show exactly what the write step will do. The backup and the record are written before the first change.

## 2. Architectural Decisions and Rejected Alternatives

| Decision | Why It Holds | Rejected Alternative |
|---|---|---|
| Bundle POSIX shell hooks alongside Markdown skills | Skills guide model behavior while hooks enforce hard boundaries deterministically. | Prompt-only instructions with zero runtime enforcement |
| `turiya` merges `settings.json` after a preview and a yes | Hooks that wait for hand-pasted JSON stay switched off for most new people | Printing the JSON only (still what `install.sh` does) |
| Undo compares each file with what setup wrote | An untouched file gets its exact old bytes back; a file edited since loses only our lines | Always copying the backup over, which would lose later edits |
| `turiya update` keeps every edited file and leaves `settings.json` alone | An update should not cost anyone their own work, or switch on something new | Overwriting with the kit's version, or merging texts line by line |
| Organize new skills in `skills/2026-wave/` | Preserves stable paths for book readers while exposing the newest Dec 2026 workflows. | Breaking book chapter URLs |

## 3. Data Flow and Failure Boundaries

1. **Configuration Boundary:** `turiya` checks the cards and the person's `settings.json` before it writes anything, and stops if either cannot be read.
2. **File Boundary:** `turiya` writes only under `~/.claude`, `~/.turiya`, and the rules files of Codex and Gemini CLI. It makes no network call.
3. **Hook Boundary:** Hooks read the event from Claude Code and answer with an exit code. `done-check.sh` lets the turn pass if it cannot read its input.
