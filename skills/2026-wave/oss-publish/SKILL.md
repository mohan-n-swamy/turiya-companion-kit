---
name: oss-publish
pillar: rigor
description: |
  Sanitize, generalize, upgrade with current web research, verify through hard leak/contract gates,
  and publish a standalone `-public` open-source twin repository from any private build while keeping
  the private source repository untouched. Ships runnable `.env`-configurable code, a zero-credential
  local demo, passing tests, rendered sanitized PNG screens, `AI-README.md`, `llms.txt`, `AGENTS.md`,
  and generalized `PRD.md`, `PR-FAQ.md`, `HLD.md`, `LLD.md`, and `RESEARCH-2026.md`.
  Triggers: "/oss-publish", "/open-source", "make a public copy of this repo", "publish -public twin",
  "generalize and open-source this project".
---

> **BOUND BY THE COMMUNICATION DOCTRINE — `~/.agents/communication-doctrine.md`. Read it before applying anything below.**
> **P** give this reader the answer first, then the depth · **C1** one idea, then a period · **C2** simple words when they are exact; do not decorate · **C3** literal first, parallel only if exact · **C4** pieces and order, do not build the picture · **C5** end on the last thing they need · **C6** write, then pass through the canons, then produce.

# /oss-publish — Zero-Leak Open-Source Generalization & Twin-Repo Publisher

Turn a private, single-company build into a gold-grade, fork-ready `-public` open-source repository without touching the private repository or leaking confidential context.

## Non-Negotiable Boundaries

1. **Two-copy invariant:** Keep the private repository untouched as the live internal source of truth. Build the public twin in a separate clean directory (`<slug>-public`) initialized with `git init -b main`. Never clone private `.git` history into the public twin.
2. **Never copy raster screenshots, PDFs, Office docs, or raw data dumps** from the private source tree. Text regex cannot inspect logos, customer names, or phone numbers baked inside `.png` or `.pdf` files. Render fresh sanitized PNG screens from HTML boards instead.
3. **Identifier-safe token replacement:** Replace single-word internal identifiers with valid underscore or PascalCase identifiers (`core_oms`, `FieldSpecialist`, `Overlay::`), never hyphenated words that break Python, Ruby, or TypeScript syntax.
4. **Zero-credential local runnability:** Every published repo must include a local demo mode, mock adapter, or SQLite/DuckDB seed so a stranger can clone, copy `.env.example`, and execute a real flow in under five minutes without external SaaS credentials.

## Procedure (Run in Strict Order)

### Step 0 — Rigor Card & Private Backup Check
1. Open `~/.agents/RIGOR-ALGORITHM.md` and write `.rigor.md` beside the workspace before editing files.
2. Check `git remote -v` on the private source repo. If it has no remote, create a **private** GitHub backup first before building the `-public` twin.

### Step 1 — First-Hand Recon & Adapter Seam Map
Read actual source files (`routes`, `schema`, `env` reads, `Dockerfile`) and list:
- Every employer, personnel, domain, IP, cloud ARN, Sheet/Slack ID, or internal API name to strip.
- Every configuration seam to expose in `.env.example` and declarative YAML/JSON config.
- Read `references/generalization-playbook.md` for proven adapter patterns across Rails, Node/TS, Python, Chrome extensions, and Obsidian vaults.

### Step 2 — Current Web Research & Discovery Keywords
Run web search on open-source alternatives, current protocol standards (`MCP`, `llms.txt`, `AGENTS.md`), and developer search terms. Synthesize findings and concrete upgrades applied into `docs/RESEARCH-2026.md`, plus 10–15 GitHub topics.

### Step 3 — Clean Orphan Materialization & Generalization
1. Materialize text and source files into an empty staging folder, excluding `.git`, `.env*`, `.gitleaks.toml`,caches, and binary dumps (`.png`, `.pdf`, `.xlsx`, `.sqlite`, `.m4a`).
2. Refactor hardcoded internal namespaces and endpoints behind `.env` variables and clean adapter interfaces.
3. Add a zero-credential local quickstart command (`bin/*-demo`, local DuckDB/SQLite seed, or mock server) and automated unit tests.

### Step 4 — Human + Machine Web Discovery Pack & Rendered Screens
1. Render at least two `1440x900` sanitized PNG screens (`docs/screens/overview.png` and `docs/screens/workflow.png`) using `python3 ~/.agents/skills/oss-publish/scripts/render-board.py`.
2. Author plain-English documentation passing `anti-slop-lint.sh --prose`:
   - `README.md` (BLUF opener, embedded screens, 5-minute quickstart, `.env` table, adaptation steps, web index links)
   - `AI-README.md` (YAML frontmatter with `capabilities`, `when_to_use`, `inputs_required`, `quickstart` + XML `<adaptation_playbook>`)
   - `llms.txt` (`llmstxt.org` root index) and `llms-full.txt` (single-file concatenated corpus of `AI-README.md`, `.env.example`, `PRD`, `PR-FAQ`, `HLD`, `LLD`, `RESEARCH-2026` for 1-fetch LLM ingestion)
   - `ai-manifest.json` (Schema.org `SoftwareSourceCode` + natural-language `searchQueries`) and `.well-known/agent.json` (Agent Card JSON descriptor)
   - `AGENTS.md` (repo build/test/invariant manual)
   - `docs/PRD.md`, `docs/PR-FAQ.md`, `docs/HLD.md` (Mermaid diagram + rejected alternatives), `docs/LLD.md` (module map + `.env` contract + runbook), and `docs/RESEARCH-2026.md`
   - `LICENSE` (MIT unless upstream requires attribution notice in `ATTRIBUTIONS.md`).

### Step 5 — Mechanical Gates, Cross-Provider Adversary Audit & Publish
1. Run tests with `PYTHONDONTWRITEBYTECODE=1` and purge `__pycache__` so bytecode constant-folding never trips secret scanners.
2. Run both bundled gates (must exit 0):
   ```bash
   python3 ~/.agents/skills/oss-publish/scripts/leak-gate.py --repo "$PUBLIC_DIR" --banlist "$BANLIST_JSON"
   python3 ~/.agents/skills/oss-publish/scripts/repo-contract-gate.py --repo "$PUBLIC_DIR"
   bash ~/.agents/skills/auteur/scripts/anti-slop-lint.sh --prose "$PUBLIC_DIR/README.md" "$PUBLIC_DIR/docs/PRD.md" "$PUBLIC_DIR/docs/PR-FAQ.md"
   ```
3. Initialize orphan git history (`git init -b main`) using GitHub noreply email (`<handle>@users.noreply.github.com`) and commit cleanly.
4. Run cross-provider adversarial review (`mcp-brain-router delegate --role adversary`) on the staged public repo; fix every finding before publishing.
5. Publish via `gh repo create <owner>/<slug>-public --public --homepage "https://<owner>.github.io/repos/<slug>-public/" --source "$PUBLIC_DIR" --push` and set GitHub description and topics.

### Step 6 — Push Web & AI Crawler Index (GitHub Pages + IndexNow)
Publish and index the machine-readable files on the open web so `GPTBot`, `ClaudeBot`, `PerplexityBot`, `OAI-SearchBot`, `Google-Extended`, and Bing/IndexNow discover the repository immediately:
```bash
python3 ~/.agents/skills/oss-publish/scripts/publish-web-ai-index.py --owner "<owner>" --repo-dir "$PUBLIC_DIR"
```
This updates `<owner>.github.io` (`robots.txt` welcoming AI bots, `.nojekyll`, `sitemap.xml`, root `llms.txt` & `llms-full.txt`, `catalog.json`, `/.well-known/ai-catalog.json`, and `/repos/<slug>/index.html` with Schema.org JSON-LD) and submits the live URLs to IndexNow (`api.indexnow.org` & `www.bing.com/indexnow`).
