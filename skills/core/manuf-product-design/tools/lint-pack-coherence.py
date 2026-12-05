#!/usr/bin/env python3
"""Cross-pack coherence linter — proves the 8 design packs thread into ONE buildable plan.

Threads checked (mechanical, no LLM):
  T1  Gate chain: every gate a later pack advances FROM is a gate an earlier pack advances TO
      (or a declared entry), i.e. no orphan stage entries.
  T2  Enum/schema references: every S*_G*, STAGE_*, and model name used in any pack's CODE
      is declared by a schema edit in that pack or an earlier one.
  T3  Anchored edits: every "Replace:" old-string targeting a prior-pack file appears verbatim
      in the cumulative corpus of earlier packs (else the executor's edit will miss).
  T4  Precondition greps: every `grep -c 'X' <file>` precondition string exists in the corpus
      of earlier packs (or same pack) — the slot-check will actually pass.
  T5  Manifest deps: ids resolve, orders topological (per pack), spec files exist.
  T6  Verifier chain: each pack's verifier expected-line (STAGE*-VERIFIED etc.) is unique.

Exit 0 = all threads hold. Exit 1 = holes listed.
"""
import json, re, sys
from pathlib import Path

import sys as _sys
ROOT = Path(_sys.argv[1]) if len(_sys.argv) > 1 else Path.cwd()
SPECS = ROOT / "specs"
packs = sorted(p for p in SPECS.iterdir() if p.is_dir())

fail = 0
def err(t, msg):
    global fail
    print(f"MISS [{t}] {msg}")
    fail = 1

def ok(t, msg):
    print(f"ok   [{t}] {msg}")

# ---- build cumulative corpora ------------------------------------------------
corpus_by_pack = {}   # pack name -> full text of ALL its spec md + json
for p in packs:
    txt = ""
    for f in sorted(p.rglob("*")):
        if f.suffix in (".md", ".json") and f.is_file():
            txt += f.read_text(errors="ignore") + "\n"
    corpus_by_pack[p.name] = txt

pack_names = [p.name for p in packs]
def corpus_before(idx, inclusive=False):
    end = idx + 1 if inclusive else idx
    return "\n".join(corpus_by_pack[n] for n in pack_names[:end])

# ---- T1: gate chain -----------------------------------------------------------
declared_to = set()          # gates reachable (a 'to' somewhere) + initial gate
declared_to.add("S1_G1_INTIMATED")  # project birth gate (default in schema)
gate_pairs = []              # (pack, action, from, to)
for i, p in enumerate(packs):
    txt = corpus_by_pack[p.name]
    for m in re.finditer(r"from:\s*'(S\d_G\d[A-Z_]*)',\s*to:\s*'((?:S\d_G\d[A-Z_]*)|ARCHIVE)'", txt):
        gate_pairs.append((p.name, m.group(1), m.group(2)))
# also single-line variants: from: 'X' ... to: 'Y' across newline
for i, p in enumerate(packs):
    txt = corpus_by_pack[p.name]
    for m in re.finditer(r"from:\s*'([A-Z0-9_]+)',\s*to:\s*'([A-Z0-9_]+)'", txt):
        gate_pairs.append((p.name, m.group(1), m.group(2)))
gate_pairs = list(dict.fromkeys(gate_pairs))
holes = []
for p in packs:
    pending = [(frm, to) for pk, frm, to in gate_pairs if pk == p.name]
    # Reachable local chains are legal; a later pack cannot supply today's entry.
    while pending:
        ready = [(frm, to) for frm, to in pending if frm in declared_to]
        if not ready:
            holes.extend((p.name, frm) for frm, _ in pending)
            break
        declared_to.update(to for _, to in ready if to != "ARCHIVE")
        pending = [pair for pair in pending if pair not in ready]
if holes:
    for pk, frm in sorted(set(holes)):
        err("T1", f"{pk}: gate action FROM '{frm}' but no earlier reachable transition advances TO it")
else:
    ok("T1", f"gate chain closed over {len(gate_pairs)} transitions, no orphan FROM-gates")

# ---- T2: enum/schema references ------------------------------------------------
# declarations: lines inside schema Edit blocks — approximate: any 'S\d_G\d\w+' or 'STAGE_\d|STEADY_STATE|LIVE_PROJECTS|ARCHIVED'
# appearing in a components/*c1* / *schema* spec file counts as declared at that pack.
decl_at = {}   # symbol -> first pack index declared
for i, p in enumerate(packs):
    for f in p.glob("components/*"):
        name = f.name.lower()
        if "schema" in name or re.search(r"c1[.-]", name):
            t = f.read_text(errors="ignore")
            for sym in re.findall(r"\b(S\d_G\d_[A-Z][A-Z_]*|STAGE_\d|STEADY_STATE|LIVE_PROJECTS|TRADE_[A-Z_]+|ADMIN_TAKEOVER|RETAIL_TAKEOVER)\b", t):
                decl_at.setdefault(sym, i)
# 001 c2 is the schema component (name has 'prisma'):
for i, p in enumerate(packs):
    for f in p.glob("components/*prisma*"):
        t = f.read_text(errors="ignore")
        for sym in re.findall(r"\b(S\d_G\d_[A-Z][A-Z_]*|STAGE_\d|STEADY_STATE|LIVE_PROJECTS)\b", t):
            decl_at.setdefault(sym, i)
t2_miss = set()
for i, p in enumerate(packs):
    txt = corpus_by_pack[p.name]
    code_only = "\n".join(re.findall(r"```[a-z]*\n(.*?)```", txt, re.S))
    for sym in set(re.findall(r"\b(S\d_G\d_[A-Z][A-Z_]*|STAGE_\d|STEADY_STATE)\b", code_only)):
        first = decl_at.get(sym)
        if first is None:
            t2_miss.add((p.name, sym, "never declared in any schema component"))
        elif first > i:
            t2_miss.add((p.name, sym, f"declared only in pack #{first+1} ({pack_names[first]})"))
if t2_miss:
    for pk, sym, why in sorted(t2_miss):
        err("T2", f"{pk}: uses '{sym}' — {why}")
else:
    ok("T2", f"{len(decl_at)} gate/status symbols all declared at-or-before first use")

# ---- T3: anchored Replace-edits resolve ----------------------------------------
# A fenced block after "Replace…:" is an OLD anchor only when the text after the fence starts with
# "with" ("Replace: <old> with …"). "Replace the X with: <new>" and "Replace the whole X: <new>" carry
# the replacement, not an anchor (2026-09-30: three such blocks in 066/213 were misread as anchors).
# An anchor resolves against the earlier packs' authored text, or against the repository's tracked
# code just before the pack was first added — packs anchor pre-existing code too (207 did).
import subprocess


# An anchor must occur verbatim (2026-10-01). Every whitespace normalization tried — collapsing,
# literal-aware collapsing, line-edge trimming — let a changed anchor pass somewhere (inside a string,
# a template or regex literal, a multi-line literal's indentation). A verbatim miss is the safe error:
# a person looks; a false match lets the executor's edit miss silently.
def _found(old, text):
    return old in text


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=60)


def _in_code_before(pack_dir, old):
    added = _git("log", "--diff-filter=A", "--format=%H", "--reverse", "--", str(pack_dir.relative_to(ROOT))).stdout.split()
    base = added[0] + "^" if added else "HEAD"
    longest = max((ln.strip() for ln in old.splitlines()), key=len)
    for hit in _git("grep", "-l", "-F", "-e", longest, base, "--").stdout.split("\n"):
        if hit and _found(old, _git("show", hit).stdout):
            return True
    return False


t3_checked = t3_missed = t3_code = 0
for i, p in enumerate(packs):
    if i == 0:
        continue
    prior = corpus_before(i)
    for f in sorted(p.glob("components/*")):
        t = f.read_text(errors="ignore")
        for m in re.finditer(r"Replace(?: the [^\n]*)?:\n+```[a-z]*\n(.*?)```", t, re.S):
            if not re.match(r"\s*\**\s*with\b", t[m.end():], re.I):
                continue  # the block is the replacement, not the old string
            old = m.group(1).rstrip("\n")   # keep leading indentation: it is part of the anchor
            if len(old) < 12:
                continue
            t3_checked += 1
            if _found(old, prior):
                continue
            if _in_code_before(p, old):
                t3_code += 1
                continue
            t3_missed += 1
            err("T3", f"{p.name}/{f.name}: Replace-anchor not found in prior packs or in code before the pack: “{old[:80]}…”")
if t3_missed == 0:
    ok("T3", f"all {t3_checked} Replace-anchors resolve ({t3_code} against code that predates their pack)")

# ---- T4: precondition greps resolve --------------------------------------------
t4_checked = t4_missed = 0
for i, p in enumerate(packs):
    both = corpus_before(i, inclusive=True)
    both_norm = re.sub(r"\s+", " ", both)
    for f in sorted(p.glob("components/*")):
        t = f.read_text(errors="ignore")
        pre = t.split("## PLACEMENT")[0]
        for m in re.finditer(r"grep -c ['\"]([^'\"]+)['\"] [^\n`]*`? *→ *`?(\d+|≥ *`?\d+)", pre):
            pat, expect = m.group(1), m.group(2)
            if expect.strip("`≥ ") == "0":
                continue  # absence checks — expected NOT to exist yet
            t4_checked += 1
            if re.sub(r"\s+", " ", pat) not in both_norm:
                t4_missed += 1
                err("T4", f"{p.name}/{f.name}: precondition grep '{pat}' never authored anywhere ≤ this pack")
if t4_missed == 0:
    ok("T4", f"all {t4_checked} presence-precondition greps resolve")

# ---- T5: manifests -------------------------------------------------------------
all_ids = set()
for p in packs:
    if not (p / "manifest.json").exists():
        continue  # non-manuf spec dir (plain docs) — only real packs carry a manifest
    man = json.loads((p / "manifest.json").read_text())
    id_list = [c["id"] for c in man["components"]]
    ids = set(id_list)
    # Ids are PACK-scoped (dir + commit prefix `specs/NNN CX` namespace them);
    # cross-pack uniqueness dropped 2026-07-17.
    if len(ids) != len(id_list):
        dup = {i for i in id_list if id_list.count(i) > 1}
        err("T5", f"{p.name}: duplicate component ids WITHIN pack: {dup}")
    all_ids |= ids
    order = {c["id"]: c["order"] for c in man["components"]}
    for c in man["components"]:
        if not (p / c["spec"]).exists():
            err("T5", f"{p.name}: manifest spec missing on disk: {c['spec']}")
        for d in c["deps"]:
            if d not in ids:
                err("T5", f"{p.name}: {c['id']} dep '{d}' not in pack")
            elif order[d] >= c["order"]:
                err("T5", f"{p.name}: {c['id']} dep '{d}' not topologically earlier")
ok("T5", f"{len(all_ids)} distinct component id labels; checked within-pack uniqueness, spec paths and DAG order") if fail == 0 or True else None

# ---- T6: verifier lines unique ---------------------------------------------------
owners = {}
for p in packs:
    # Output definitions own signals; prose and grep references do not.
    emitted = re.findall(r"(?m)^\s*(?:echo\b|printf\b|(?:print|console\.log)\s*\()(.*)", corpus_by_pack[p.name])
    literals = [text for line in emitted for _, text in re.findall(r"(['\"])(.*?)\1", line)]
    literals += re.findall(r"(?m)^\s*echo\s+([A-Z0-9_-]+-VERIFIED)(?:\s|$)", corpus_by_pack[p.name])
    for signal in set(re.findall(r"(?<![\w-])([A-Z0-9][A-Z0-9_-]*-VERIFIED)(?![\w-])", "\n".join(literals))):
        owners.setdefault(signal, []).append(p.name)
for signal, names in sorted(owners.items()):
    if len(names) > 1:
        err("T6", f"verifier signal {signal} is shared by packs {names}")
if all(len(names) == 1 for names in owners.values()):
    ok("T6", f"verifier signals unique across packs: {sorted(owners)}")


# ---- T7: golden-thread lifecycle trace ------------------------------------------
# The canonical end-to-end chain a single project must be able to walk. Each hop:
# (action, from-gate, to-gate). Verified against the gate_pairs actually authored.
_gt = ROOT / "specs" / "golden-thread.json"
GOLDEN = [tuple(h) for h in json.loads(_gt.read_text())] if _gt.exists() else []
authored_pairs = {(frm, to) for _, frm, to in gate_pairs}
t7_miss = 0
prev_to = None
for action, frm, to in GOLDEN:
    if prev_to is not None and frm != prev_to:
        err("T7", f"chain break in GOLDEN table itself: {frm} does not continue {prev_to}")
        t7_miss += 1
    if (frm, to) not in authored_pairs:
        err("T7", f"lifecycle hop {action}: {frm} → {to} NOT authored in any pack")
        t7_miss += 1
    prev_to = to
if not GOLDEN:
    ok("T7", "no specs/golden-thread.json — lifecycle trace skipped (define one for multi-stage projects)")
elif t7_miss == 0:
    ok("T7", f"golden thread continuous: {len(GOLDEN)} hops, project walks birth → S6_G3_CLOSED with no seam")

# ---- T8: coupling hotspots (fault-isolation watch-list) -------------------------
# Which real source files does more than one pack EDIT? Those are the bridges where
# a break in one pack can reach another. Report = the watch-list; ≥4 packs = hotspot flag.
edit_targets = {}
for i, p in enumerate(packs):
    for fl in p.glob("components/*"):
        txt = fl.read_text(errors="ignore")
        for m in re.finditer(r"^###? .*?[Ee]dit.*?[—-]?\s*`?([a-zA-Z0-9_/\[\]\.-]+\.(?:ts|tsx|prisma|json|md))`?", txt, re.M):
            edit_targets.setdefault(m.group(1), set()).add(p.name[:3])
        for m in re.finditer(r"EDIT `([^`]+)`", txt):
            for path in re.findall(r"[a-zA-Z0-9_/\[\]\.-]+\.(?:ts|tsx|prisma|json)", m.group(1)):
                edit_targets.setdefault(path, set()).add(p.name[:3])
shared = {k: v for k, v in edit_targets.items() if len(v) > 1}
for path, pks in sorted(shared.items(), key=lambda kv: -len(kv[1])):
    tag = "HOTSPOT" if len(pks) >= 4 else "shared"
    print(f"     [T8] {tag}: {path} edited by packs {sorted(pks)}")
ok("T8", f"{len(shared)} shared surfaces mapped (the fault-isolation watch-list); hotspots need a regression run of ALL prior suites when touched")

print("---")
if fail:
    print("COHERENCE: HOLES FOUND — fix the MISS lines above.")
    sys.exit(1)
print("COHERENCE: ALL THREADS HOLD — the 8 packs form one connected buildable plan.")
