# Prose & Rigor Guide for `/oss-publish`

## 1. Rigor Card (`.rigor.md`) Before Editing
Write `.rigor.md` in the workspace before touching files:
1. **Objective & Flawless (`F1..Fn`):** State the single outcome and pair every flawless condition with an executable command.
2. **Must / Must Not (`N1..Nm`):** List fatal failure modes (employer tokens, personnel names, cloud IDs, private `.git` history, missing `.env.example`, missing `llms-full.txt`) and pair each row with a deterministic gate command.
3. **Micro Checklist:** Run unit tests (`PYTHONDONTWRITEBYTECODE=1`), `leak-gate.py`, `repo-contract-gate.py`, and `prose-lint.py` on every repository before publishing.

## 2. Plain-English Writing Rules
- **Answer first:** State what the repository does, who it is for, and how to run it in the first paragraph.
- **One idea per sentence:** Prefer short, literal sentences over marketing adjectives.
- **Exact nouns and commands:** Name actual files, environment variables, ports, and test commands; never invent metrics or benchmarks.
