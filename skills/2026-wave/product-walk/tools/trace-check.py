#!/usr/bin/env python3
"""trace-check — no approved item disappears between concept, PRD, design and build.

    trace-check SPEC_DIR                      check every stage of the pack
    trace-check SPEC_DIR --stage prd          check one stage (the PRD-lock gate uses this)
    trace-check SPEC_DIR --stage prd --prd-content FILE
                                              check prospective PRD text before it is written

TRACE.md (in SPEC_DIR):

    Extraction review: reviews/trace-extraction.md
    Stage design: prompts/*.txt, ui-flow.md          (optional; overrides the default files)
    Stage contract: pack/*/lld.md, components/*.md

    | ID | Approved in | Item | Status |
    |---|---|---|---|
    | C-01 | ../../ops-control-tower/README.md:42 | station-level lab floor | CARRY |
    | C-03 | notes/heatmap.md:7 | sample heat map | DROPPED at design: replaced by X — approved by the owner 2026-09-27, decision: decisions/D-12.md |

Rules.
- Every row in the table is an item. A row whose first cell is not an ID (C-01, R12-3 …) fails.
- CARRY: the ID appears as a whole word in every stage. Stages, in order: prd, design,
  contract. Defaults: prd = prd.md; design = ui-flow.md, design/*.md, design/prompts/**;
  contract = lld.md, architecture.md, components/*.md, manifest.json. A `Stage <name>:` line
  replaces a default and must match files. prd, design and contract must exist for a full
  check; a backend-only pack says `Stage design: none — <reason>`. A --stage stage must exist.
- DROPPED at <stage>: stages before it still carry the ID. The date must be real. The
  decision file must hold a line `Approved: drop <ID> at <stage> by the owner <same date>`, with
  no not/rejected/pending/awaiting on that line. Only the owner approves a drop.
- The extraction review file must contain `Result: PASS` and `Table: <sha>` for the current
  table (print it with --table-sha): any change to an ID, source, item or status is re-reviewed.
- A spec created from TRACE_CUTOFF (2026-09-27) needs TRACE.md; created = git first-add
  date, else directory birth time (a restored copy with no history fails closed). Older
  specs without TRACE.md get a warning. Once a TRACE.md exists it is enforced in full.
Reads files only. Exit: 0 ok (or legacy warning) · 1 a trace failed · 2 usage.
"""
import datetime as dt, hashlib, os, re, subprocess, sys
from pathlib import Path

CUTOFF = dt.date.fromisoformat(os.environ.get("TRACE_CUTOFF", "2026-09-27"))
DEFAULTS = {
    "prd": ["prd.md"],
    "design": ["ui-flow.md", "design/*.md", "design/prompts/**/*"],
    "contract": ["lld.md", "architecture.md", "components/*.md", "manifest.json"],
}
ORDER = ["prd", "design", "contract"]
REQUIRED = ["prd", "design", "contract"]   # a backend-only pack declares "Stage design: none — <reason>"
ID_RE = re.compile(r"^[A-Z][A-Z0-9]*-\d+(?:-\d+)?$")
DROP_RE = re.compile(r"^DROPPED at (\w+):\s*(.+?)\s*(?:—|--|-)\s*approved by the owner (\d{4}-\d{2}-\d{2}),\s*decision:\s*(\S+)\s*$")
NEGATIVE = re.compile(r"\b(not|reject\w*|pending|awaiting|declined|unapproved)\b", re.I)


def created(spec):
    dates = []
    try:
        out = subprocess.run(["git", "-C", str(spec), "log", "--diff-filter=A", "--format=%cs", "--reverse", "--", "."],
                             capture_output=True, text=True, timeout=20).stdout.split()
        if out:
            dates.append(dt.date.fromisoformat(out[0]))
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass
    if dates:
        return dates[0]
    # No git history: directory birth time. File mtimes are not used: a new spec holding
    # one copied old asset would pass as legacy. A restored legacy copy fails closed instead.
    st = spec.stat()
    return dt.date.fromtimestamp(getattr(st, "st_birthtime", st.st_mtime))


def resolve(spec, ref):
    p = Path(os.path.expanduser(ref.strip()))
    return p if p.is_absolute() else spec / p


def carried(iid, texts):
    pat = re.compile(rf"(?<![A-Za-z0-9-]){re.escape(iid)}(?![A-Za-z0-9]|-\d)")
    return any(pat.search(t) for t in texts)


def real_date(s):
    try:
        dt.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    spec = Path(argv[0]).expanduser().resolve()
    only = argv[argv.index("--stage") + 1] if "--stage" in argv else None
    prd_override = Path(argv[argv.index("--prd-content") + 1]) if "--prd-content" in argv else None
    override = (argv[argv.index("--override") + 1], Path(argv[argv.index("--override") + 2])) if "--override" in argv else None
    if not spec.is_dir() or (only and only not in ORDER):
        print(f"trace-check: bad spec dir or stage: {spec} {only or ''}", file=sys.stderr)
        return 2
    trace = spec / "TRACE.md"
    if not trace.is_file():
        born = created(spec)
        if born >= CUTOFF:
            print(f"TRACE FAIL: {spec.name} was created {born} and has no TRACE.md. List every approved upstream item "
                  f"(concepts, PR-FAQ, decisions, research) with an ID and its source line before the PRD. See trace-check.py beside walk-check.py")
            return 1
        print(f"TRACE WARN: {spec.name} predates the trace gate ({born}) and has no TRACE.md; approved items are not traced")
        return 0

    fails = []
    text = trace.read_text()

    # stages: declared globs replace defaults; a declared stage must match files
    globs = dict(DEFAULTS)
    declared = []
    exempt = set()
    for m in re.finditer(r"^Stage (\w+):\s*(.+?)\s*$", text, re.M):
        if m.group(1) not in ORDER:
            fails.append(f"unknown stage '{m.group(1)}' (stages: {', '.join(ORDER)})")
            continue
        if re.match(r"none\b", m.group(2), re.I):
            if m.group(1) != "design" or not re.search(r"\bnone\s*(?:—|--|-)\s*\S", m.group(2)):
                fails.append(f"'Stage {m.group(1)}: none' needs a reason ('none — <reason>'), and only design may be none")
            globs[m.group(1)] = []
            exempt.add(m.group(1))
            continue
        globs[m.group(1)] = [g.strip() for g in m.group(2).split(",") if g.strip()]
        declared.append(m.group(1))
    present = {s: sorted({p for g in globs[s] for p in spec.glob(g) if p.is_file() and p.name != "TRACE.md"}) for s in ORDER}
    if "--stage-of" in argv:
        target = (spec / argv[argv.index("--stage-of") + 1]).resolve()
        # every stage the file belongs to: stage globs may overlap, and each must still hold
        print(" ".join(s for s in ORDER if target in [p.resolve() for p in present[s]] or
                       any(target.match(str(spec / g)) for g in globs[s])))
        return 0
    texts = {s: [p.read_text(errors="replace") for p in present[s]] for s in ORDER}
    if override is not None:              # prospective content of one file, before it is written
        tgt = (spec / override[0]).resolve()
        found = False
        for s in ORDER:
            for i, q in enumerate(present[s]):
                if q.resolve() == tgt:
                    texts[s][i] = override[1].read_text(errors="replace"); found = True
        if not found:                     # a new file: it joins the stage its path belongs to
            for s in ORDER:
                if any(tgt.match(str(spec / g)) for g in globs[s]):
                    present[s].append(tgt); texts[s].append(override[1].read_text(errors="replace"))
                    break
    if prd_override is not None:
        present["prd"] = [spec / "prd.md"]
        texts["prd"] = [prd_override.read_text(errors="replace")]
    must_exist = [only] if only else [s for s in dict.fromkeys(REQUIRED + declared) if s not in exempt]
    for s in must_exist:
        if not present[s]:
            fails.append(f"stage {s} has no files ({', '.join(globs[s])}); add a 'Stage {s}: <globs>' line to TRACE.md if the pack keeps them elsewhere")
    stages = [s for s in ORDER if present[s] and (only is None or s == only)]

    # rows: every table row is an item, parsed strictly
    rows = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0].lower() == "id" or all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        if len(cells) < 4 or not ID_RE.match(cells[0]):
            fails.append(f"TRACE.md line {n} is not a valid item row (| ID | Approved in | Item | Status |): {line.strip()[:80]}")
            continue
        rows.append((cells[0], cells[1], cells[2], "|".join(cells[3:]).strip()))
    if not rows:
        fails.append("TRACE.md lists no approved items (an empty trace is a declaration, not a trace)")
    ids = [r[0] for r in rows]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        fails.append(f"{dup} appears more than once in TRACE.md")

    table_sha = hashlib.sha256("\n".join(sorted("|".join(r) for r in rows)).encode()).hexdigest()[:16]
    if "--table-sha" in argv:
        print(table_sha)
        return 0
    # extraction review: passed, and of this exact table (IDs, sources, items and statuses)
    m = re.search(r"^Extraction review:\s*(\S.*?)\s*$", text, re.M)
    if not m:
        fails.append("TRACE.md has no 'Extraction review: <file>' line. Someone other than the author must check that every approved item was extracted")
    else:
        rev = resolve(spec, m.group(1))
        body = rev.read_text(errors="replace") if rev.is_file() else ""
        listed = re.search(r"^IDs:\s*(.*)$", body, re.M)
        if not re.search(r"^Result:\s*PASS\s*$", body, re.M):
            fails.append(f"extraction review {m.group(1)} is missing or has no 'Result: PASS' line")
        elif not re.search(rf"^Table:\s*{table_sha}\s*$", body, re.M):
            fails.append(f"extraction review {m.group(1)} is of a different table (needs 'Table: {table_sha}'). "
                         "Any change to an ID, source, item or status needs the review again")

    for iid, source, item, status in rows:
        src = re.match(r"^(.*?)(?::(\d+))?$", source)
        if not source.startswith(("http://", "https://")):
            f = resolve(spec, src.group(1)) if src and src.group(1) else None
            if f is None or not f.is_file():
                fails.append(f"{iid} ({item}): approved-in source not found: {source}")
            elif src.group(2) and int(src.group(2)) > len(f.read_text(errors="replace").splitlines()):
                fails.append(f"{iid} ({item}): approved-in line {src.group(2)} is past the end of {src.group(1)}")
        if status == "CARRY":
            need = stages
        elif status.startswith("DROPPED"):
            d = DROP_RE.match(status)
            if not d or d.group(1) not in ORDER or not real_date(d.group(3)):
                fails.append(f"{iid} ({item}): drop without the owner's approval in the required form: "
                             "'DROPPED at <stage>: <reason> — approved by the owner YYYY-MM-DD, decision: <file>'")
                continue
            dec = resolve(spec, d.group(4))
            lines = dec.read_text(errors="replace").splitlines() if dec.is_file() else []
            stmt = re.compile(rf"^\s*(?:\*\*)?Approved(?:\*\*)?:\s*drop\s+{re.escape(iid)}\s+at\s+{d.group(1)}\s+by\s+the\s+owner\s+{d.group(3)}\b", re.I)
            ok = [l for l in lines if stmt.search(l) and not NEGATIVE.search(l)]
            if not ok:
                fails.append(f"{iid} ({item}): decision file {d.group(4)} has no line 'Approved: drop {iid} at {d.group(1)} by the owner {d.group(3)}'")
                continue
            need = [s for s in stages if ORDER.index(s) < ORDER.index(d.group(1))]
        else:
            fails.append(f"{iid}: unknown status '{status}' (CARRY, or DROPPED at <stage>: … approved by the owner …). "
                         "Leaving a stage out is a drop and needs the owner's approval")
            continue
        for s in need:
            if not carried(iid, texts[s]):
                where = ", ".join(str(p.relative_to(spec)) if spec in p.parents else str(p) for p in present[s][:4])
                fails.append(f"{iid} ({item}), approved in {source}, is not carried in {s} ({where}). "
                             f"Carry it, or record the owner's approved drop in TRACE.md")

    for f in fails:
        print(f"TRACE FAIL: {f}")
    if fails:
        return 1
    print(f"TRACE OK: {len(rows)} approved item(s) carried through {', '.join(stages)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
