# Working-Backwards PR-FAQ — Turiya Companion Kit — Production AI Skills & Harness Gates

**Release Summary:** `turiya-companion-kit` gives engineering and operations teams a self-hosted, open-source implementation of Turiya Companion Kit — Production AI Skills & Harness Gates that configures via `.env` and runs on standard infrastructure in minutes.

## Press Release

Operations and engineering teams often rebuild the same internal workflows behind closed doors or pay per-seat SaaS markups for rigid tools that cannot match their field reality. `turiya-companion-kit` open-sources a battle-tested implementation of Turiya Companion Kit — Production AI Skills & Harness Gates, stripped of all single-company assumptions and packaged with clear adapter boundaries, synthetic demo data, and machine-readable agent documentation.

Any team can fork `turiya-companion-kit`, supply their own `.env` inputs and taxonomy config, and deploy locally or in production with Docker, Python, or Node. AI coding assistants such as Claude Code, Codex, and Cursor can read `AI-README.md` and `llms.txt` to wire custom ERP, CRM, or warehouse adapters in a single session.

## External Adopter FAQ

**Q1: How long does it take to run locally after cloning?**
Under five minutes. Copy `.env.example` to `.env` and run the quickstart commands in `README.md`. Synthetic fixtures let you inspect the workflow before connecting live credentials.

**Q2: Do I need to rewrite source files to use my own company name, channels, or rules?**
No. Organization names, endpoints, thresholds, and credentials sit in `.env` and declarative config files. External system specifics live behind narrow adapter modules documented in `docs/LLD.md`.

**Q3: What license governs this repository?**
MIT License. You can fork, modify, self-host, and use it commercially without restriction.

## Internal Engineering & Security FAQ

**Q4: How do we prevent tenant or employer data from ever entering a public fork?**
The repository starts from a clean git history, excludes raw exports and binary dumps, validates every commit through `gitleaks`, and ships only synthetic fixtures.

**Q5: What happens when an upstream API or model provider is slow or unavailable?**
Inbound webhooks persist raw payloads before processing, outbound writes carry idempotency keys with bounded exponential backoff, and model-backed paths fail open to deterministic rules or explicit human queues.
