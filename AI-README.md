---
repo: "mohan-n-swamy/turiya-companion-kit"
title: "Turiya Companion Kit — Production AI Skills & Harness Gates"
license: "MIT"
keywords: [claude-code, claude-skills, agent-skills, ai-agents, agent-harness, product-management, software-engineering, productivity, prompt-engineering, workflows]
capabilities:
  - "Core book skills (`council`, `brutal-honesty`, `bluf`, `book-distill`, `capture-lesson`, `antifragile-advisor`, manufacturing gates)."
  - "14 late-2026 wave skills under `skills/2026-wave/` including `product-walk`, `harness-stripping`, `wayfinder`, `wizard`, and `oss-publish`."
  - "Nine drop-in safety and quality hooks (`hooks/careful-gate.sh`, `freeze-gate.sh`, `claim-vgate.sh`, `dep-gate.sh`, `manuf-pack-validate.sh`)."
when_to_use:
  - "The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, `pdf-tools`, and `slack`)."
  - "Most prompt collections fail on real operational software because they lack blocking pre-tool hooks, multi-provider adversarial verification, and structured product-discovery gates. `turiya-companion-kit` packages tested skills alongside POSIX shell hooks that enforce safety and verification."
inputs_required:
  - "CLAUDE_CONFIG_DIR: Target harness directory where `./install.sh` links skills and hooks"
quickstart:
  - "brew install mohan-n-swamy/tap/turiya-skills"
  - "./install.sh"
  - "bash scripts/leak-sweep.sh"
---

# Turiya Companion Kit — Production AI Skills & Harness Gates — Machine-Readable Agent Guide

The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, `pdf-tools`, and `slack`).

<problem_patterns>
Most prompt collections fail on real operational software because they lack blocking pre-tool hooks, multi-provider adversarial verification, and structured product-discovery gates. `turiya-companion-kit` packages tested skills alongside POSIX shell hooks that enforce safety and verification.
</problem_patterns>

<architecture_map>
Key modules and entry points in this repository:
  - `skills/core/`: Foundational skills referenced in *Same Starting Line*
  - `skills/2026-wave/`: 14 late-2026 operational, lean, investigation, and open-source publishing skills
  - `hooks/`: PreToolUse and Stop shell gates
  - `install.sh & scripts/leak-sweep.sh`: Idempotent installer and secret/PII scanner
</architecture_map>

<inputs_and_configuration>
Every organization-specific value enters through `.env` (copied from `.env.example`) or external adapter files. No source edit is needed to change organization names, endpoints, database URLs, webhook secrets, or thresholds.
</inputs_and_configuration>

<adaptation_playbook>
When a human asks an AI coding agent to deploy or adapt `turiya-companion-kit` into their stack:
  1. Run `./install.sh` to wire core skills, or run `./install.sh --update` to refresh them after an upgrade.
</adaptation_playbook>

<reference_docs>
- Product Requirements: `docs/PRD.md`
- Working-Backwards PR-FAQ: `docs/PR-FAQ.md`
- High-Level Architecture: `docs/HLD.md`
- Low-Level Interfaces & Runbook: `docs/LLD.md`
- Coding Agent Rules: `AGENTS.md`
</reference_docs>
