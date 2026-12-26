# AGENTS.md — Turiya Companion Kit — Production AI Skills & Harness Gates

Read this file first before modifying `turiya-companion-kit`.

## Purpose

The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, and `pdf-tools`).

## Commands

```bash
brew install mohan-n-swamy/tap/turiya-skills
./turiya --dry-run
./install.sh
bash tests/selftest.sh             # everything, including tests/test_turiya.py
bash scripts/leak-sweep.sh
```

## Module Map

  - `skills/core/`: Foundational skills referenced in *Same Starting Line*
  - `skills/2026-wave/`: 13 late-2026 operational, lean, investigation, and open-source publishing skills
  - `hooks/`: PreToolUse and Stop shell gates
  - `turiya`: Guided setup, tour, doctor, update, remove and undo (one Python file, standard library only)
  - `catalog/`: One card per piece, as `key: <JSON value>` lines; `turiya list` and the README table are built from it
  - `rules/start.md`: The working rules that setup adds to a person's rules file
  - `install.sh & scripts/leak-sweep.sh`: Idempotent installer and secret/PII scanner

## Invariants

1. Keep all organization names, credentials, domains, and thresholds in `.env` or external config files. Never hardcode company names, host IPs, or secrets in source files.
2. Deterministic business logic belongs in code and lookup tables, not inside LLM prompts.
3. Update `docs/HLD.md`, `docs/LLD.md`, and `.env.example` in the same commit whenever an interface or environment variable changes.
4. Run `bash tests/selftest.sh` and a secret scan before opening a pull request.
5. Test `turiya` only with a throwaway `HOME`. Never run setup against a real home folder from a test.
6. Edit a card in `catalog/`, then paste the output of `./turiya list --markdown` into the README table.
