#!/usr/bin/env python3
"""walk-check — is a spec's walk done, as counts? (manuf-product-design step 3d)

    walk-check.py <spec dir>

Reads <spec>/walk/counts.json, the one fixed file every walk writes, small or product-sized:

    {"outcome": {"metric": "days from request to approval", "baseline": 12, "target": 5, "unit": "days"},
     "roles": [{"role": "approver", "confirmed_by": "<a named holder of the role>", "date": "2026-11-20"},
               {"role": "auditor", "waived": "<the owner's reason, 15 characters or more>"}],
     "rounds": [{"round": 1, "walker": "gemini", "attacker": "claude", "new_claims_stood": 14,
                 "W1": 3, "W2": 0, "W3": 1, "W4": 0, "W5": 0, "W6": 2, "W7": 0, "W8": 0,
                 "size": {"boxes": 9, "elements": 31, "screens": 6}, "adds": 12, "cuts": 3}, ...]}

Done means all of these, and nothing else counts as done:
- at least two rounds;
- the last two rounds each added no claim that stood (new_claims_stood is 0);
- W1 to W8 of the last round are all 0;
- the outcome names a metric and a unit, with a baseline number and a different target number;
- at least one role is listed, and each is confirmed by a named person on a real date, or waived
  with a reason;
- every round records the size of the map (boxes, elements, screens), its adds and its cuts, and
  either some round cut something or the file gives "no_cuts_reason" (15 characters or more);
- in every round the walker and the attacker are named and are different providers
  ("claude-sonnet", "haiku" and "anthropic/opus" are one provider; a same-provider read is not a
  second read). Which providers may be used at all is rule A30's business, not this check's.

A count may be written 0 or 0.0. A missing count is not zero. A file holds one shape only.

Two other shapes:
- {"not_needed": "<reason>"}: no step in this pack is taken by a person. The reason is at
  least 15 characters. This is the author's word; checklist item F73 reviews it.
- {"see": "../NNN-product"}: a slice pack whose walk was run once for the whole product.
  The named folder is checked instead. One hop only.

A spec created from WALK_CUTOFF (2026-11-24) needs the file; created is read the way
trace-check.py reads it. An older spec without one gets a warning and passes.
Two honest states that are not done, and how they are written:
- no second provider could be reached: the round has "attacker": "none". The walk is handed over, not done.
- nobody has confirmed a role yet: {"role": "approver", "pending": "<who is to be asked>"}.
Every fault is printed, not only the first kind.

When the last round records which PRD it read ("read": {"file": "prd.md", "sha": "<12 hex>"}) and that file has
changed since, the walk is not done: walk what changed. A round with no "read" is not checked for this.

This checks what a walk reported. It cannot tell whether the walk was honest, whether the named
person read their flow, or whether the outcome is the right one.
Reads files only. Exit: 0 ok (or legacy warning) · 1 the walk is not done · 2 usage.
"""
import datetime as dt, importlib.util, json, os, re, sys
from pathlib import Path

CUTOFF = dt.date.fromisoformat(os.environ.get("WALK_CUTOFF", "2026-11-24"))
COUNTS = [f"W{n}" for n in range(1, 9)]
_tc = importlib.util.spec_from_file_location("trace_check", Path(__file__).resolve().parent / "trace-check.py")
trace_check = importlib.util.module_from_spec(_tc)
_tc.loader.exec_module(trace_check)   # one definition of "when was this spec created"


FAMILY = {"claude": "claude", "anthropic": "claude", "sonnet": "claude", "haiku": "claude", "opus": "claude", "fable": "claude"}   # a model name alone still names its provider


def provider(name):
    """The provider of a backend name: 'claude-sonnet', 'haiku', 'anthropic/opus' -> 'claude'; 'Gemini 3' -> 'gemini'.
    A name that holds no known word is its own provider, by its first word."""
    words = re.findall(r"[a-z]+", str(name or "").lower())
    return next((FAMILY[w] for w in words if w in FAMILY), words[0] if words else "")


def is_count(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 and x == int(x)


def is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def text(x, least=1):
    return isinstance(x, str) and len(x.strip()) >= least


def world(d, rounds):
    """The three checks against the world: an outcome number, a real person per role, size and cuts."""
    bad = []
    o = d.get("outcome")
    if not isinstance(o, dict) or not text(o.get("metric")) or not text(o.get("unit")):
        bad.append("outcome needs a metric and a unit: the one number the product must move")
    elif not is_number(o.get("baseline")) or not is_number(o.get("target")):
        bad.append("outcome needs a baseline number and a target number")
    elif o["baseline"] == o["target"]:
        bad.append("outcome target equals its baseline; the product moves nothing")
    roles = d.get("roles")
    if not isinstance(roles, list) or not roles:
        bad.append("roles lists no role; each role's flow is confirmed by a person who holds it, or waived by the owner")
    else:
        for i, r in enumerate(roles, 1):
            name = r.get("role") if isinstance(r, dict) else None
            if not text(name):
                bad.append(f"role {i} has no name")
            elif "pending" in r:
                bad.append(f"role {name}: not confirmed yet (pending: {r['pending']}); the walk is handed over, not done")
            elif "waived" in r:
                if not text(r["waived"], 15):
                    bad.append(f"role {name}: a waiver needs the owner's reason, at least 15 characters")
            elif not text(r.get("confirmed_by")):
                bad.append(f"role {name}: no named person confirmed this flow, and it is not waived")
            else:
                try:
                    dt.date.fromisoformat(str(r.get("date")))
                except ValueError:
                    bad.append(f"role {name}: confirmed with no real date (YYYY-MM-DD)")
    sized = True
    for i, r in enumerate(rounds, 1):
        size = r.get("size")
        if not isinstance(size, dict) or not all(is_count(size.get(k)) for k in ("boxes", "elements", "screens")):
            bad.append(f"round {i} does not record the size of the map (boxes, elements, screens)"); sized = False
        for k in ("adds", "cuts"):
            if not is_count(r.get(k)):
                bad.append(f"round {i} has no whole number for {k}"); sized = False
    if sized and not any(r["cuts"] for r in rounds) and not text(d.get("no_cuts_reason"), 15):
        bad.append("no round cut anything; if nothing was deleted you cut too little, or give no_cuts_reason")
    return bad


def faults(d):
    if not isinstance(d, dict):
        return ["counts.json is not an object"]
    shapes = [k for k in ("rounds", "not_needed", "see") if k in d]
    if len(shapes) != 1:
        return [f"counts.json must hold exactly one of rounds, not_needed, see; it holds {shapes or 'none'}"]
    if "see" in d:
        return ["see must name the product folder, as a path"]
    if "not_needed" in d:
        why = d["not_needed"]
        return [] if isinstance(why, str) and len(why.strip()) >= 15 else ["not_needed needs the reason, at least 15 characters"]
    rounds = d.get("rounds")
    if not isinstance(rounds, list) or not all(isinstance(r, dict) for r in rounds):
        return ["counts.json has no list of rounds"]
    bad = []
    if len(rounds) < 2:
        bad.append(f"{len(rounds)} round(s) recorded; done needs two rounds running that find nothing new")
    for i, r in enumerate(rounds, 1):
        w, a = provider(r.get("walker")), provider(r.get("attacker"))
        none = [k for k in ("walker", "attacker") if str(r.get(k) or "").strip().lower() == "none"]   # the word itself, not a name that starts with it
        if none:
            bad.append(f"round {i} had no second read ({' and '.join(none)} is none); the walk is handed over, not done")
        elif not w or not a:
            bad.append(f"round {i} does not name both the walker and the attacker")
        elif w == a:
            bad.append(f"round {i}: {r.get('walker')} and {r.get('attacker')} are one provider; that is not a second read")
        for k in COUNTS + ["new_claims_stood"]:
            if not is_count(r.get(k)):
                bad.append(f"round {i} has no whole number for {k}")
    bad += world(d, rounds)
    for i, r in list(enumerate(rounds, 1))[-2:]:        # every fault is printed, so nothing hides behind the first kind
        if is_count(r.get("new_claims_stood")) and r["new_claims_stood"]:
            bad.append(f"round {i} added {int(r['new_claims_stood'])} claim(s) that stood; the last two rounds must add none")
    if rounds:
        open_ = [f"{k}={int(rounds[-1][k])}" for k in COUNTS if is_count(rounds[-1].get(k)) and rounds[-1][k]]
        if open_:
            bad.append("counts not at zero in the last round: " + ", ".join(open_))
    return bad


def stale(d, where):
    """The PRD moved on after the last round read it."""
    rounds = d.get("rounds") if isinstance(d, dict) else None
    read = rounds[-1].get("read") if isinstance(rounds, list) and rounds and isinstance(rounds[-1], dict) else None
    if not isinstance(read, dict) or not text(read.get("file")) or not text(read.get("sha")):
        return []
    f = where / read["file"]
    if not f.is_file():
        return [f"the last round read {read['file']}, which is no longer there"]
    import hashlib
    try:
        now = hashlib.sha256(f.read_bytes()).hexdigest()[:12]
    except OSError as e:
        return [f"the last round read {read['file']}, which cannot be read now: {e}"]
    return [] if now == read["sha"].strip().lower() else [f"{read['file']} has changed since the last round read it ({read['sha']} then, {now} now); walk what changed"]


def main(argv):
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    spec = Path(argv[0]).expanduser().resolve()
    if not spec.is_dir():
        print(f"walk-check: not a spec dir: {spec}", file=sys.stderr)
        return 2
    f, where = spec / "walk" / "counts.json", spec
    for hop in (1, 2):
        if not f.is_file():
            if hop == 1:
                born = trace_check.created(spec)
                if born < CUTOFF:
                    print(f"WALK WARN: {spec.name} predates the walk gate ({born}) and has no walk/counts.json; the walk was not checked")
                    return 0
                print(f"WALK FAIL: {spec.name} was created {born} and has no walk/counts.json. Run step 3d of manuf-product-design "
                      f"and write the counts, or record not_needed with its reason. See ~/.claude/skills/product-walk/tools/walk-check.py")
            else:
                print(f"WALK FAIL: {spec.name} points at {where}, which has no walk/counts.json")
            return 1
        try:
            d = json.loads(f.read_text())
        except (OSError, ValueError) as e:   # unreadable, not UTF-8 or not JSON
            print(f"WALK FAIL: {f} cannot be read as JSON: {e}")
            return 1
        if hop == 1 and isinstance(d, dict) and list(d) == ["see"] and isinstance(d["see"], str) and d["see"].strip():
            where = (spec / d["see"]).resolve()
            f = where / "walk" / "counts.json"
            continue
        break
    if hop == 2 and isinstance(d, dict) and "see" in d:
        print(f"WALK FAIL: {f} points on again; a slice names the product folder directly")
        return 1
    bad = faults(d) + stale(d, where)
    for b in bad:
        print(f"WALK FAIL: {where.name}: {b}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
