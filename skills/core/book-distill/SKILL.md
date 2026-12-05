---
name: book-distill
description: Distill a book/PDF/doc into a grounded, on-demand Claude skill (the user's rig over book-to-skill). Extract → parallel chapter synthesis → glossary/patterns/cheatsheet → wire index → OB-capture. Fold-by-domain, never one-skill-per-book.
pillar: effectiveness
argument-hint: <path-to-doc>... [target-skill-slug]
---


# /book-distill — book → grounded skill (the user's rig)

the user's adaptation of `book-to-skill`. Reuses its `extract.py` (upstream updates flow); encodes HIS conventions on top: **fold-by-domain**, **OB-capture**, **pillar frontmatter**, **parallel orchestrator-writes** (dodges the SendMessage gap + routes skill-directory writes through the main session by workflow discipline).

Args: `<path-to-doc>...` (one or more; PDF/EPUB/DOCX/TXT/MD/HTML/RTF/MOBI) and optional final `target-skill-slug` (existing skill to FOLD into, or new slug).

## Pillars this honors
- **Fold-by-domain, not one-per-book** (anti-fracture). One `distributed-systems` skill folds DDIA + papers; don't spawn 50 thin skills. Before creating new, check for an existing domain skill to fold into.
- **Notes capture is recommended** (the compounding move). A book read once must become queryable across every surface, not just CC.
- **Source→claim** (Truth). Chapters extracted from the actual file, never training-data recall.

## Step 1 — Classify + extract
Ask the user: **technical** (code/tables/formulas → docling, ~1.5s/pg) or **text-heavy** (prose → pdftotext, instant)? Then:

```bash
python3 ~/.claude/skills/book-to-skill/scripts/extract.py <paths...> --mode <technical|text> --install-missing yes
```

Output: `<tmp>/book_skill_work/full_text.txt` + `metadata.json`. Read metadata for pages/words/tokens/chapters.

## Step 2 — Cost gate
Emit `[COST: ~N source tokens · ~M output tokens · ~K agents]` before generating. If >50k tokens, use grep/sed slicing (NOT a full Read of full_text.txt) — REPL-style, keeps generation cost proportional to output.

## Step 3 — Map chapter offsets
```bash
FT=<tmp>/book_skill_work/full_text.txt
sed -n '1,160p' "$FT"   # ToC
grep -niE "^\s*(chapter|part|introduction|conclusion)" "$FT"   # markers
# locate each chapter title in BODY (skip ToC region) to get line ranges
```

## Step 4 — Decide target (fold vs new)
- If `target-skill-slug` given AND exists → **fold** into `~/.claude/skills/<slug>/` (add `chapters/`, merge glossary/patterns/cheatsheet, append index).
- If not given → propose the domain skill to fold into (list existing book-grounded skills) OR a new `author-concept` slug. **Default to folding** if a domain skill fits.
- New skill frontmatter MUST carry `pillar:` and a description matching the user's voice.

## Step 5 — Chapter synthesis (CODEX-DEFAULT, token-saving)

**Default engine = Codex** (separate quota, conserves Claude tokens). Codex synthesizes each chapter and stages it in `/tmp`; the orchestrator relays into the skill dir (the Claude orchestrator writes by workflow discipline; no scope gate enforces this).

Per chapter, run (can parallelize via multiple background Bash calls):
```bash
mkdir -p /tmp/<slug>_chapters
codex exec --skip-git-repo-check -s workspace-write -c 'model_reasoning_effort="medium"' \
  "Read lines <start> to <end> of /tmp/.../full_text.txt via: sed -n '<start>,<end>p' <file>. \
   Synthesize a dense reference file for Chapter N '<Title>' of '<Book>' by <Author>. \
   Extract STRUCTURE not summary; preserve the author's EXACT framework names; 800-1200 tokens; \
   practitioner voice ('Use X when Y'). Sections: # Chapter N: Title / ## Core Idea / ## Frameworks Introduced \
   (name + when-to-use + how) / ## Key Concepts / ## Mental Models / ## Anti-patterns / \
   (## Code Examples + ## Reference Tables ONLY if technical) / ## Key Takeaways / ## Connects To. \
   Write ONLY the markdown to /tmp/<slug>_chapters/chNN-<slug>.md" < /dev/null
```
Then YOU (orchestrator): `Read` each `/tmp/<slug>_chapters/*.md` and `Write` it to `~/.claude/skills/<slug>/chapters/`. (Relay is cheap; Codex did the expensive reasoning.)

**Fallback engine = Claude agents** (if codex unavailable/errors): dispatch `general-purpose` Agents in parallel, each returns chapter markdown as its final message (agents must NOT write — the orchestrator writes; no hook blocks subagent ~/.claude/ writes); orchestrator writes. Sonnet for bounded extraction; Opus if Sonnet quota hit. Orchestrator always Opus.

## Step 6 — Supporting files (Codex-default)
Have Codex read the staged `/tmp/<slug>_chapters/*.md` and emit three files to `/tmp/<slug>_chapters/`, then relay:
- `glossary.md` (every term, alphabetical, `**Term** — def (Ch N)`, ≤1500 tok)
- `patterns.md` (techniques: when/how/trade-off, ≤2000 tok)
- `cheatsheet.md` (decision tables + quick rules, ≤1000 tok)
Orchestrator Reads + Writes them into the skill dir. (Fallback: orchestrator synthesizes directly from chapter content already in context.)

## Step 7 — Wire the index
Edit the target `SKILL.md` to add a **Book-Grounded Reference Layer** section: Chapter Index table (links to chapters/) + Topic Index (alphabetical term → chapter) + Supporting Files links. If folding into an existing applied-lens skill, KEEP the lens as the front door; the book layer is on-demand depth. Front-load SKILL.md (<4000 tok body); compaction truncates from the end.

## Step 8 — Capture to your notes (recommended — the compounding move)
Save a dense `REFERENCE —` summary of the book's named frameworks + their when/how + how they map to the user's own principles into your notes system (if you have one). This makes the book findable in later sessions, not just this one.

## Step 9 — Verify + report
V-gate: `ls chapters/*.md | wc -l` == chapter count · no empty files · all SKILL.md links resolve. Report: files written, framework count, OB-capture confirmation, fold-or-new decision.

## Scope-gate note
`scope-gate.sh` is not installed; it does not block writes to `~/.claude/skills/` or distinguish orchestrator from subagent writes. Agents return content and the orchestrator writes (Step 5) as workflow discipline, not hook enforcement.

## What this is NOT
- NOT one-skill-per-book (fold by domain).
- NOT a summary generator (extract structure / named frameworks).
- NOT RAG (compile-time reasoning structure, not query-time chunk retrieval) — for cross-50-book search use NotebookLM/OB instead.
