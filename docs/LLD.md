# Low-Level Design (LLD) & Operations Runbook — Turiya Companion Kit — Production AI Skills & Harness Gates

This document defines the module responsibilities, environment contract, and operational procedures for `turiya-companion-kit`.

## 1. Module and File Inventory

| Path | Responsibility |
|---|---|
| `skills/core/` | Foundational skills referenced in *Same Starting Line* |
| `skills/2026-wave/` | 13 late-2026 operational, lean, investigation, and open-source publishing skills |
| `turiya` | Guided setup, list, tour, doctor, update, add, remove, undo. One Python 3.8+ file, standard library only |
| `catalog/<id>.yaml` | One card per piece. Each line is `key: <JSON value>`. `skills.yaml` also lists the Start skills (`includes`); `safety-checks.yaml` lists the hooks and their events (`hooks`) |
| `rules/start.md` | Text of the marked block that setup adds to rules files |
| `hooks/` | PreToolUse, PostToolUse and Stop shell gates |
| `tests/selftest.sh`, `tests/test_turiya.py` | Hook fixtures and installer checks; the `turiya` tests, each in a throwaway `HOME` |
| `install.sh & scripts/leak-sweep.sh` | Idempotent installer and secret/PII scanner |

## 2. Environment Variable Contract

| Variable | Default / Example | Required | Description |
|---|---|---|---|
| `HOME` | your home folder | Yes | `turiya` and `install.sh` work in `$HOME/.claude` |
| `CLAUDE_CONFIG_DIR` | not read | No | `turiya` prints a note if it points somewhere other than `$HOME/.claude` |

### What `turiya` keeps in `~/.turiya`

| Path | Content |
|---|---|
| `state.json` → `files` | For each changed file: its piece, its kind (`file`, `block` or `json`), a hash of the old content (`orig`), a hash of what setup wrote (`sha`), and whether the person edited it between two setups (`edited`). Rules files also have a hash of the marked block alone (`block`). `was` is the hash of the version being replaced; it is there only while files are being written |
| `state.json` → `dirs`, `hooks` | Folders that setup created, and hook entries that it added |
| `backup/<path>` | The exact old file. The folder is readable only by its owner, because settings can hold tokens |
| `previous/<path>` | The version before the last change to a file that was already set up. Undo does not use it |

Undo reads this record. If the file still matches `sha`, the old bytes come back. If it does not, only the marked block or the added hook entries are taken out. A skill or hook file that the person edited stays. `~/.turiya` is deleted when nothing is left to undo.

Update reads the same record. It replaces a file only if the file still matches `sha` (or `was`), and a rules block only if the block matches `block`. Everything else stays and is listed. It does not change `settings.json`, does not put deleted files back, and does not delete files that the kit no longer has. If an earlier run was cut short and left files that update does not write, it lists them and says to run `turiya`.

Exit codes: 0 worked, 1 stopped or found a problem, 2 command not known, 130 interrupted.

## 3. Extension Recipe

1. To add a piece, write `catalog/<id>.yaml`, add its public name to `test_cards_are_complete_and_honest`, and paste `./turiya list --markdown` into the README.
2. Run `./install.sh` to copy all skills, or run `./install.sh --update` to refresh them after an upgrade.

## 4. Operations Runbook

### 1. Install skills and hooks locally

```bash
./install.sh
```

### 2. Run repository leak sweep

```bash
bash scripts/leak-sweep.sh
```

### 3. Set up, check and undo with `turiya`

```bash
./turiya --dry-run
./turiya
./turiya doctor
./turiya update
./turiya undo
```

### 4. Run every test

```bash
bash tests/selftest.sh
```
