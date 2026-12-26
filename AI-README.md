---
repo: "mohan-n-swamy/turiya-companion-kit"
title: "Turiya Companion Kit — Production AI Skills & Harness Gates"
license: "MIT"
keywords: [claude-code, claude-skills, agent-skills, ai-agents, agent-harness, product-management, software-engineering, productivity, prompt-engineering, workflows]
capabilities:
  - "Core book skills (`council`, `brutal-honesty`, `bluf`, `book-distill`, `capture-lesson`, `antifragile-advisor`, manufacturing gates)."
  - "13 late-2026 wave skills under `skills/2026-wave/` including `product-walk`, `harness-stripping`, `wayfinder`, `wizard`, and `oss-publish`."
  - "Ten safety and quality hooks (including `hooks/done-check.sh`, `careful-gate.sh`, `freeze-gate.sh`, `claim-vgate.sh`, `dep-gate.sh`, `manuf-pack-validate.sh`)."
  - "Guided setup with preview, backup, merge into `settings.json` and full undo (`./turiya`), plus `turiya tour`, `doctor`, `update`, `list`, `add` and `remove`."
when_to_use:
  - "The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, and `pdf-tools`)."
  - "Most prompt collections fail on real operational software because they lack blocking pre-tool hooks, multi-provider adversarial verification, and structured product-discovery gates. `turiya-companion-kit` packages tested skills alongside POSIX shell hooks that enforce safety and verification."
inputs_required:
  - "None. Setup asks its questions and always uses `~/.claude`"
quickstart:
  - "brew install mohan-n-swamy/tap/turiya-skills"
  - "./turiya tour"
  - "./turiya --dry-run"
  - "./turiya"
  - "./install.sh"
  - "bash scripts/leak-sweep.sh"
---

# Turiya Companion Kit — Production AI Skills & Harness Gates — Machine-Readable Agent Guide

The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, and `pdf-tools`).

<problem_patterns>
Most prompt collections fail on real operational software because they lack blocking pre-tool hooks, multi-provider adversarial verification, and structured product-discovery gates. `turiya-companion-kit` packages tested skills alongside POSIX shell hooks that enforce safety and verification.
</problem_patterns>

<architecture_map>
Key modules and entry points in this repository:
  - `skills/core/`: Foundational skills referenced in *Same Starting Line*
  - `skills/2026-wave/`: 13 late-2026 operational, lean, investigation, and open-source publishing skills
  - `hooks/`: PreToolUse and Stop shell gates
  - `turiya`: Guided setup, tour, doctor, update, remove and undo (one Python file, standard library only)
  - `catalog/`: One card per piece, as `key: <JSON value>` lines; `turiya list` and the README table are built from it
  - `rules/start.md`: The working rules that setup adds to a person's rules file
  - `install.sh & scripts/leak-sweep.sh`: Idempotent installer and secret/PII scanner
</architecture_map>

<inputs_and_configuration>
The kit reads no `.env` file. `turiya` asks its questions when it runs. The two optional modes are switch files in `~/.claude/state/`.
</inputs_and_configuration>

<adaptation_playbook>
When a human asks an AI coding agent to deploy or adapt `turiya-companion-kit` into their stack:
  1. Run `./turiya --dry-run`, show the person every change it lists, and run `./turiya --yes` only after they agree. `./turiya undo --yes` reverses it.
  2. For all 45 skills, run `./install.sh`, or run `./install.sh --update` to refresh them after an upgrade.
</adaptation_playbook>

<reference_docs>
- Product Requirements: `docs/PRD.md`
- Working-Backwards PR-FAQ: `docs/PR-FAQ.md`
- High-Level Architecture: `docs/HLD.md`
- Low-Level Interfaces & Runbook: `docs/LLD.md`
- Coding Agent Rules: `AGENTS.md`
</reference_docs>
