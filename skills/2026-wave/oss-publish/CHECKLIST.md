# Checklist — oss-publish

Source sha: de1600ae3abac25e
Evaluated at completion claims against `SKILL.md` in this directory.
No AUTO checks are declared because repository paths and custom employer banlists vary per invocation;
all four items are REVIEW checks evaluated against completed gate outputs in the session.

## 1. Done means

FLAWLESS:

## 2. Must not

MUST NOT:

| # | Must never happen | Source | Check |
|---|---|---|---|
| 1 | Clone private git commit history or copy private raster screenshots, PDFs, or raw dumps into the public twin | source: "Never clone private `.git` history into the public twin."; source: "Never copy raster screenshots, PDFs, Office docs, or raw data dumps" | `REVIEW: Was the public twin materialized into a clean directory initialized with git init -b main, excluding private .git history and raw raster/PDF/Office dumps, with fresh PNG screens rendered via render-board.py?` |
| 2 | Publish a `-public` repository without passing leak-gate, repo-contract-gate, and prose-lint | source: "Run all three bundled gates (must exit 0):" | `REVIEW: Did leak-gate.py, repo-contract-gate.py, and prose-lint.py all execute and exit 0 on the target repository after the final edit?` |
| 3 | Skip cross-provider adversarial review before publishing or claiming completion | source: "Run cross-provider adversarial review" | `REVIEW: Did a cross-provider adversary pass inspect the sanitized public repository and were all findings resolved before completion?` |
| 4 | Publish without web-findable AI discovery manifests (`llms-full.txt`, `ai-manifest.json`, GitHub Pages + IndexNow push) | source: "Publish and index the machine-readable files on the open web" | `REVIEW: Were llms-full.txt, ai-manifest.json, and .well-known/agent.json generated and pushed to the web AI index (GitHub Pages + IndexNow)?` |

## 3. End
