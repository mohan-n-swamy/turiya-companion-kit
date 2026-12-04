# Product Requirements Document — Turiya Companion Kit — Production AI Skills & Harness Gates

The official open-source skill and hook companion repository for *Same Starting Line*, updated with the late-2026 wave of cross-provider skills (`product-walk`, `five-step`, `harness-stripping`, `ponytail`, `caveman`, `rebase-to-latest`, `ship-verify`, `to-questionnaire`, `wizard`, `wayfinder`, `oss-publish`, `narrate`, `pdf-tools`, and `slack`).

## 1. Problem

Most prompt collections fail on real operational software because they lack blocking pre-tool hooks, multi-provider adversarial verification, and structured product-discovery gates. `turiya-companion-kit` packages tested skills alongside POSIX shell hooks that enforce safety and verification.

## 2. Users and Jobs-to-be-Done

| Persona | Job-to-be-Done |
|---|---|
| Reader of *Same Starting Line* | Install the exact skills, council advisors, and manufacturing gates described in the book with `./install.sh`. |
| AI-Native Product Builder | Use `/product-walk`, `/five-step`, `/wayfinder`, and `/oss-publish` across Claude Code, Codex, and Cursor. |

## 3. Core Capabilities

- Core book skills (`council`, `brutal-honesty`, `bluf`, `book-distill`, `capture-lesson`, `antifragile-advisor`, manufacturing gates).
- 14 late-2026 wave skills under `skills/2026-wave/` including `product-walk`, `harness-stripping`, `wayfinder`, `wizard`, and `oss-publish`.
- Nine drop-in safety and quality hooks (`hooks/careful-gate.sh`, `freeze-gate.sh`, `claim-vgate.sh`, `dep-gate.sh`, `manuf-pack-validate.sh`).

## 4. Configurable Inputs

Adopters configure the system for their own organization without editing core application logic:

| Variable | Default / Example | Purpose |
|---|---|---|
| `CLAUDE_CONFIG_DIR` | `~/.claude` | Target harness directory where `./install.sh` links skills and hooks |

## 5. Phasing and Stability Exit Criteria

1. **Phase 1 (Local Synthetic Run):** Clone the repository, copy `.env.example` to `.env`, and run the quickstart commands against synthetic seed data. Exit criterion: smoke checks pass with zero external credentials.
2. **Phase 2 (Read-Only Shadow Wiring):** Connect read-only credentials or webhook listeners in shadow/dry-run mode. Exit criterion: 100 consecutive events or queries reconcile cleanly against source records.
3. **Phase 3 (Production Cutover):** Enable live writes, alerts, or routing behind bounded retry and idempotency guards.

## 6. Non-Goals

- Shipping organization-specific business rules hardcoded in application source.
- Storing credentials, personal customer records, or tenant URLs inside version control.
- Replacing deterministic validation or arithmetic with unconstrained model prompts.
