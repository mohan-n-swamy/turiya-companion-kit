# AGENTS.md — Turiya Companion Kit — Production AI Skills & Harness Gates

Read this file first before modifying `turiya-companion-kit`.

## Purpose

The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, `pdf-tools`, and `slack`).

## Commands

```bash
brew install mohan-n-swamy/tap/turiya-skills
./install.sh
bash scripts/leak-sweep.sh
```

## Module Map

  - `skills/core/`: Foundational skills referenced in *Same Starting Line*
  - `skills/2026-wave/`: 14 late-2026 operational, lean, investigation, and open-source publishing skills
  - `hooks/`: PreToolUse and Stop shell gates
  - `install.sh & scripts/leak-sweep.sh`: Idempotent installer and secret/PII scanner

## Invariants

1. Keep all organization names, credentials, domains, and thresholds in `.env` or external config files. Never hardcode company names, host IPs, or secrets in source files.
2. Deterministic business logic belongs in code and lookup tables, not inside LLM prompts.
3. Update `docs/HLD.md`, `docs/LLD.md`, and `.env.example` in the same commit whenever an interface or environment variable changes.
4. Run the repository smoke check and secret scan before opening a pull request.
