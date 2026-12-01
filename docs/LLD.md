# Low-Level Design (LLD) & Operations Runbook — Turiya Companion Kit — Production AI Skills & Harness Gates

This document defines the module responsibilities, environment contract, and operational procedures for `turiya-companion-kit`.

## 1. Module and File Inventory

| Path | Responsibility |
|---|---|
| `skills/core/` | Foundational skills referenced in *Same Starting Line* |
| `skills/2026-wave/` | 11 late-2026 operational, lean, investigation, and open-source publishing skills |
| `hooks/` | PreToolUse and Stop shell gates |
| `install.sh & scripts/leak-sweep.sh` | Idempotent installer and secret/PII scanner |

## 2. Environment Variable Contract

| Variable | Default / Example | Required | Description |
|---|---|---|---|
| `CLAUDE_CONFIG_DIR` | `~/.claude` | Yes | Target harness directory where `./install.sh` links skills and hooks |

## 3. Extension Recipe

1. Run `./install.sh` to wire core skills, or symlink individual folders from `skills/2026-wave/` into `~/.agents/skills/`.

## 4. Operations Runbook

### 1. Install skills and hooks locally

```bash
./install.sh
```

### 2. Run repository leak sweep

```bash
bash scripts/leak-sweep.sh
```
