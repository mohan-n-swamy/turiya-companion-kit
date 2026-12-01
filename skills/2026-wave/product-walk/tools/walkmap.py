#!/usr/bin/env python3
"""walkmap — the product's map as one file, the checks code can make on it, and every output made from it.

    walkmap.py check   <spec folder>        print the classes of gap, then every gap, code can find in walk/map.json; exit 1 if any
    walkmap.py check   <spec folder> --classes-only   print the classes and the count, not the lines
    walkmap.py counts  <spec folder>        print the size of the map and the count of gaps (the code half of W2)
    walkmap.py build   <spec folder>        write the outputs under walk/: boxes.md, flows.md, stories.md, screens.md,
                                            master-data.md, must-not.md, checklists.md, handoffs.md, readers.md, charts/*.md
    walkmap.py build   <spec folder> --check  exit 1 if an output on disk is not what the map gives (stale or hand-edited)

The map is walk/map.json. Its shape is in references/map.md. Nothing here calls a model: these are the gaps and the
outputs that follow from the map alone (rule A1). What needs reading, such as whether an answer is true to the PRD, is
the walk's job (tools/walkrun.py), not this file's.

A gap is one line: its kind, where it is, and what is wrong. Each gap counts once in W2.
Exit: 0 clean · 1 gaps found, or an output is stale · 2 usage or an unreadable map.
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

SEVEN = ["why", "who", "what", "when", "where", "how", "how_much"]
SOURCES = {"bring", "other", "master", "computed", "carried"}   # how an element gets into a box
LINES = ["who_where", "brought", "shows", "says", "does", "taps", "next", "revision", "wrong"]
WORDS = ["lean", "simple", "elegant", "efficient", "thoughtful"]
# What no box asks. Each is answered once for the whole product: an answer, or "not needed" with the reason.
PRODUCT = {"record": "Who did what and when is kept, for every act a must-not or a dispute could turn on. And how the tool learns that its record disagrees with the world (a count, a scan, a dispute), who may say so, and how it is corrected without erasing what was recorded.",
           "load": "How many of each thing at once, and how long the slowest act may take.",
           "adoption": "Why each person would use it, and what they do today that it replaces.",
           "carry_over": "What exists today (records, work in progress) and how it gets in, the day the product switches over, and the way back.",
           "access": "How a person with no login is let in, and what stops a link reaching the wrong person.",
           "offline": "What happens to work done with no signal, and to two edits of the same thing.",
           "privacy": "Which elements hold personal data, including images of people, who may see them, and how long they are kept.",
           "language": "The language and the reading level of each kind of user.",
           "waiting": "Where the time goes today: in the steps, or in waiting between them.",
           "cost": "What it costs to build and run against what the outcome number is worth."}
# Nine more subjects no box asks, same answer shape. Two more (handoffs.md, checklists.md) are made by code and need no answer.
SUBJECTS = {"programme": "The whole set of the main thing (a programme, a fleet, a portfolio) as a subject of its own: how many in each state or stage, what is late or stuck against plan, what is held and what is free, the cost in total and per unit, what each person and each outside party can take on, the time a thing takes end to end, and the list of what could go wrong.",
            "readers": "For every reader, in the flow or only watching: the first question they open the tool to answer, and the next few.",
            "measures": "Every measure a person watches has a definition, what it is counted over, a target or threshold with its keeper, and a way to the records behind it.",
            "feeders": "What feeds the boxes and is not in Settings: people joining and leaving, assignment, an approver away, a new site, unit or category, an outside party coming on or dropped, other systems, clocks and calendars, records carried over, an upstream plan or budget. For each: who keeps it current, and what happens when it is late, wrong or empty.",
            "dossier": "For each main entity, one place that holds everything the model knows about it over its life.",
            "time": "Every stage, and every dated obligation on a thing (return by, expiry, renewal), has a start, a limit, an expected date and an actual; where each comes from; who sets a plan or target; and how a person sees where things wait, and on whom.",
            "evidence": "For every upload (photo, document, checklist): who checks it, where, across what, and where the complete set is seen with what is owed.",
            "rules": "Who may do what, and by which rule: each rule a decision or a refusal rests on, which rule wins when two meet, who may override it and how that is recorded, and which two acts one person may not both do. A person can see the rule that produced a decision about them.",
            "exits": "Every way a main thing leaves besides the normal close: cancelled, expired, lost, rejected, written off, handed back. For each: who may say so, what state it ends in, and what happens to work and money in flight."}
LIFE = ["approve", "applies_from", "in_flight", "correct", "renew", "retire"]
TIME = ["start", "limit", "expected", "actual", "plan_set_by"]
MEASURE = ["counts", "over", "bad_when", "records"]
HOMES = ["history", "issues", "documents", "compliance"]
# Every v2 check, once, with its source (spec.md "The checks"). A gap from a built check starts with [id]. check_ids.py holds this table to the spec, the tests and the sources.
CHECKS = {
    "Y-E1": {"source": "Yourdon, JESA ch. 18, context diagram and event list", "rule": "each thing that comes in across the edge is needed to detect an event or to make a response", "kind": "edge", "built": True},
    "Y-E2": {"source": "Yourdon, JESA ch. 18, context diagram and event list", "rule": "each thing that goes out across the edge answers an event", "kind": "edge", "built": True},
    "Y-E3": {"source": "Yourdon, JESA ch. 18, context diagram and event list", "rule": "each event that is not timed has something coming in that lets the product know it happened; a timed event has its schedule", "kind": "edge", "built": True},
    "Y-E4": {"source": "Yourdon, JESA ch. 18, context diagram and event list", "rule": "each event leaves an effect: something goes out, something is stored, or a state changes", "kind": "edge", "built": True},
    "Y-E5": {"source": "Yourdon, JESA ch. 18, terminators", "rule": "outside parties are roles, not named people, and sources, not handlers; none is a person inside the map", "kind": "edge", "built": True},
    "Y-E6": {"source": "Yourdon, JESA ch. 18, non-events", "rule": "for each outside party, what the product does when the party fails to act", "kind": "edge", "built": True},
    "M-1": {"source": "Mohan, 2026-11-25", "rule": "every input of every box is filled by a box, a tank or an outside party that exists", "kind": "trace", "built": True},
    "M-2": {"source": "Mohan, 2026-11-25", "rule": "outside needs the owner's ruling id; one the session wrote is a draft", "kind": "trace", "built": True},
    "M-3": {"source": "Mohan, 2026-11-25", "rule": "every chain of M-1 ends at an outside party, or at a box with no input that an event starts", "kind": "trace", "built": True},
    "Y-9a": {"source": "Yourdon, JESA chapter 9, as quoted by arckit.org/guide/dfd.html", "rule": "no box with inputs and no output", "kind": "trace", "built": True},
    "Y-9b": {"source": "Yourdon, JESA chapter 9, as quoted by arckit.org/guide/dfd.html", "rule": "no box with outputs and no input or event", "kind": "trace", "built": True},
    "Y-9c": {"source": "Yourdon, JESA chapter 9, as quoted by arckit.org/guide/dfd.html", "rule": "a tank that is only read or only written is a mistake, unless shared with an outside party", "kind": "tank", "built": True},
    "F-1": {"source": "Hollnagel, FRAM handbook 2018", "rule": "each box answers six things: input, output, what must be true first, what it uses up, what controls it, and time; none hangs loose", "kind": "box", "built": True},
    "Y-1": {"source": "Yourdon, JESA 14.1", "rule": "every element and tank a box names is in the dictionary", "kind": "tank", "built": True},
    "Y-2": {"source": "Yourdon, JESA 14.1", "rule": "every dictionary entry is used by a box, or it is a ghost", "kind": "tank", "built": True},
    "Y-3": {"source": "Yourdon, JESA 14.2", "rule": "a box has its answers and a sheet, or is opened into smaller boxes, never both", "kind": "sheet", "built": True},
    "Y-4": {"source": "Yourdon, JESA 14.2", "rule": "every step sheet belongs to a box", "kind": "sheet", "built": True},
    "Y-5": {"source": "Yourdon, JESA 14.2", "rule": "the sheet shows every input of the box, and its acts make every output", "kind": "sheet", "built": True},
    "Y-6": {"source": "Yourdon, JESA 14.3", "rule": "every name a sheet uses is an input of that box, a tank it reads, or a part of one", "kind": "sheet", "built": True},
    "Y-7": {"source": "Yourdon, JESA 14.4", "rule": "each dictionary entry is referenced by a sheet, a box or another entry", "kind": "tank", "built": True},
    "Y-8": {"source": "Yourdon, JESA 14.5", "rule": "every tank is a main thing, a link between two, or master data; every main thing has a tank", "kind": "thing", "built": True},
    "Y-9": {"source": "Yourdon, JESA 14.5", "rule": "one name for one thing in boxes, screens, tanks and things", "kind": "thing", "built": True},
    "Y-10": {"source": "Yourdon, JESA 14.5", "rule": "a main thing's attributes are dictionary entries", "kind": "thing", "built": True},
    "Y-11": {"source": "Yourdon, JESA 14.5", "rule": "some box creates each main thing and each link, and some box ends it", "kind": "thing", "built": True},
    "Y-12": {"source": "Yourdon, JESA 14.5", "rule": "every attribute is set by some box and read by some box", "kind": "thing", "built": True},
    "Y-13": {"source": "Yourdon, JESA 14.6", "rule": "every main thing with states has a state table; every box that moves a state is on it", "kind": "thing", "built": True},
    "Y-14": {"source": "Yourdon, JESA 14.6", "rule": "every state change is caused by an event or a box result that is in the map", "kind": "thing", "built": True},
    "Y-15": {"source": "Yourdon, JESA 14.6", "rule": "every state change's effect is an output of a box", "kind": "thing", "built": True},
    "Y-L": {"source": "Yourdon, JESA ch. 9 and 14, leveling", "rule": "what crosses a stage equals what crosses the boxes inside it", "kind": "level", "built": True},
    "I-1": {"source": "FIPS 183, 3.3.2.7", "rule": "a child diagram covers exactly its parent box", "kind": "level", "built": True},
    "C-1": {"source": "CRUD matrix", "rule": "each main thing has a create, a read, a change and an end, by role; a blank is a question to the owner", "kind": "thing", "built": True},
}


class Map:
    def __init__(self, d):
        self.d = d
        self.people = {p["id"]: p for p in d.get("people", [])}
        self.screens = {s["id"]: s for s in d.get("screens", [])}
        self.master = {m["id"]: m for m in d.get("master_data", [])}
        self.tanks = {t["id"]: t for t in d.get("tanks") or [] if isinstance(t, dict) and t.get("id")}
        self.dictionary = {str(e.get("name", "")).strip() for e in (d.get("dictionary") or []) if isinstance(e, dict) and e.get("name")}
        self.dict_part_of = {str(e.get("name", "")).strip(): e.get("part_of") for e in (d.get("dictionary") or []) if isinstance(e, dict) and e.get("name")}
        self.stages = d.get("stages", [])
        self.boxes = d.get("boxes", [])
        self.box = {b["id"]: b for b in self.boxes}
        self.sheets = [s for s in d.get("sheets") or [] if isinstance(s, dict)]   # sheets kept at the top level, each naming its box
        self.skipped = 0                                  # checks not made because of the slice
        self.drafts = []                                  # outside parties the session wrote and the owner has not ruled (M-2): counted, not gaps
        self.outs = {str(o["id"]): o for o in d.get("outside") or [] if isinstance(o, dict) and o.get("id")}
        self.events = [e for e in d.get("events") or [] if isinstance(e, dict)]
        self.resp = {r for e in self.events for r in e.get("responses") or []}          # boxes an event lists
        self.reach, todo = set(), [r for r in self.resp if r in self.box]               # boxes an event's response leads to
        while todo:
            b = todo.pop()
            if b not in self.reach:
                self.reach.add(b)
                todo += [x["to_box"] for x in self.box[b].get("out", []) if x.get("to_box") in self.box]
        self.order = {b["id"]: i for i, b in enumerate(sorted(self.boxes, key=lambda b: (self.stage_pos(b.get("stage")), key(b["id"]))))}

    def stage_pos(self, sid):
        return next((i for i, s in enumerate(self.stages) if s["id"] == sid), len(self.stages))

    def in_order(self):
        return sorted(self.boxes, key=lambda b: self.order[b["id"]])

    def name(self, pid):
        if isinstance(pid, str) and pid.startswith("system:"):   # a system as keeper: print its own name
            return pid[7:].strip()
        return self.people.get(pid, {}).get("name", pid) if pid not in (None, "tool") else "the tool"

    def screen(self, sid):
        return self.screens.get(sid, {}).get("name", sid) if sid else None

    # ---- the pivot: every row that names one person, in the order of work (walk.md 4.8)
    def rows(self, pid):
        out = []
        for b in self.in_order():
            for e in b.get("elements", []):
                if e.get("source") == "bring" and e.get("by") == pid:
                    out.append(("supply", b, e))
            if b.get("person") == pid:
                out.append(("act", b, b))
            for t in b.get("tracks", []):
                if t.get("person") == pid:
                    out.append(("track", b, t))
        for m in self.master.values():
            if m.get("keeper") == pid:
                out.append(("keep", None, m))
        return out


def sheet_for(m, bid):
    """A box's step sheet, kept on the box itself or, by its id, in the map's top-level 'sheets' list."""
    b = m.box.get(bid, {})
    if b.get("sheet"):
        return b["sheet"]
    return next((s for s in m.sheets if s.get("box") == bid), None)


def key(box_id):
    return [int(x) if x.isdigit() else x for x in re.split(r"[.\-]", str(box_id))]


def shaped(v):
    """An answer-shaped value (text, or not needed with its reason) as text, or None when it is open."""
    return ans({"answers": {"v": v}}, "v")


def nn(v):
    return isinstance(v, dict) and v.get("held") == "not needed"


def lacks(v, names):
    """The names an object of answer-shaped lines leaves open. The whole object may be 'not needed' with its reason."""
    if nn(v):
        return [] if shaped(v) else list(names)
    v = v if isinstance(v, dict) else {}
    return [n for n in names if shaped(v.get(n)) is None]


def ans(holder, q):
    """The text of one of the seven answers, or None when it is open. 'not needed' needs its reason."""
    a = (holder.get("answers") or {}).get(q)
    if isinstance(a, str):
        a = {"text": a}
    if not isinstance(a, dict):
        return None
    t = (a.get("text") or "").strip()
    if a.get("held") == "not needed":
        return f"not needed: {a.get('reason', '').strip()}" if (a.get("reason") or "").strip() else None
    return t or None


# ------------------------------------------------------------------ v2: the edge, the event list, tracing (spec.md; ids are in CHECKS)

def fill(e):
    """What fills an element: ("box"|"tank"|"outside", id), ("bad", "") for a malformed fills, or None. The old source field maps onto it (map.md 3)."""
    f = e.get("fills")
    if f is not None:
        ks = [k for k in ("box", "tank", "outside") if isinstance(f, dict) and f.get(k)]
        return (ks[0], str(f[ks[0]])) if len(ks) == 1 else ("bad", "")
    s = e.get("source")
    return ("box", e["from_box"]) if s == "carried" and e.get("from_box") else ("tank", e["master"]) if s == "master" and e.get("master") else None


def edge(m, v, skip):
    """From the edge inward: the outside parties and the event list, Y-E1 to Y-E6 (Yourdon, JESA ch. 18). A map that draws neither pays one gap."""
    if not m.outs and not m.events:
        return v("Y-E", "map", "the map names no outside party and no event: the edge was never drawn")
    detect = {str(e.get("detected_by")) for e in m.events if e.get("detected_by")}
    for oid, o in m.outs.items():
        if o.get("kind") not in ("role", "organisation", "system"):
            v("Y-E5", oid, f"outside party '{oid}' has no kind: a role, an organisation or a system")
        if not str(o.get("name", "")).strip():
            v("Y-E5", oid, f"outside party '{oid}' has no name")
    for b in m.in_order():
        bid, sk = b["id"], skip(b["id"])
        if b.get("person") in m.outs:
            v("Y-E5", bid, f"box {bid} has outside party '{b['person']}' as its person: an outside party is a source, not a handler", sliced=sk)
        for e in b.get("elements", []):
            f = fill(e)
            if f and f[0] == "outside" and bid not in m.reach and e.get("name") not in detect:
                v("Y-E1", e.get("id", f"{bid}:{e.get('name')}"), f"'{e.get('name')}' comes in from outside ('{f[1]}') to box {bid}, and no event's response uses it", sliced=sk)
        for x in b.get("out", []):
            if x.get("to") in m.outs and bid not in m.reach:
                v("Y-E2", bid, f"box {bid} sends '{x.get('result')}' out to '{x['to']}', and no event's response leads to this box", sliced=sk)
    for ev in m.events:
        eid, timed = ev.get("id", "?"), ev.get("from") == "time"
        rb = [m.box[r] for r in ev.get("responses") or [] if r in m.box]
        if not timed and ev.get("from") not in m.outs:
            v("Y-E5", eid, f"event {eid} comes from '{ev.get('from')}', who is not an outside party in the map")
        if not (ev.get("responses") or []) or len(rb) < len(ev["responses"]):
            v("Y-E4", eid, f"event {eid} has no response box" if not rb else f"event {eid} lists a response box that is not in the map")
        for b in rb:
            if not (b.get("out") or b.get("keeps")):
                v("Y-E4", eid, f"event {eid}: its response, box {b['id']}, makes nothing: no output and nothing stored", sliced=skip(b["id"]))
        if timed:
            if not str(ev.get("schedule", "")).strip():
                v("Y-E3", eid, f"event {eid} is timed and has no schedule")
        else:
            d = str(ev.get("detected_by") or "")
            if not any(d in (e.get("name"), e.get("id")) for b in rb for e in b.get("elements", [])) or not d:
                v("Y-E3", eid, f"event {eid} is not timed and nothing a responding box takes in lets the product know it happened (detected_by: '{d or 'not said'}')")
            if shaped(ev.get("non_event")) is None:
                v("Y-E6", eid, f"event {eid}: what the product does when it does not happen is not said (non_event)")


def sccs(nodes, adj):
    """Tarjan's strongly connected components of the graph `adj` (feeder -> set of boxes it feeds), restricted to `nodes`."""
    index, low, on_stack, stack, idx, out = {}, {}, {}, [], [0], []

    def go(v):
        index[v] = low[v] = idx[0]
        idx[0] += 1
        stack.append(v)
        on_stack[v] = True
        for w in adj.get(v, ()):
            if w not in nodes:
                continue
            if w not in index:
                go(w)
                low[v] = min(low[v], low[w])
            elif on_stack.get(w):
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack[w] = False
                comp.append(w)
                if w == v:
                    break
            out.append(comp)

    for v in nodes:
        if v not in index:
            go(v)
    return out


def trace(m, v, skip):
    """From each box outward: M-1 every input has a filler that exists, M-2 an outside party the owner has not ruled is a draft, M-3 every chain ends
    at the edge or at a box an event starts, Y-9b no result from nothing. A return of work (work comes back round) is not an error, but a loop of boxes
    that never reaches an outside party or an event anywhere on it is a gap under M-3 naming the boxes (a chain checked box by box cannot find this alone)."""
    t = lambda cid, where, what, sliced=False: v(cid, where, what, "trace", sliced)
    for oid, o in m.outs.items():
        rb = str(o.get("ruled_by") or "")
        if not rb or rb.startswith("draft:"):
            m.drafts.append(f"[M-2] outside party '{oid}' is a draft: only the owner says what comes from outside")
    feeds = {}                                           # a box that fills an input -> (that input, the box it is in)
    for b in m.in_order():
        bid, sk = b["id"], skip(b["id"])
        for e in b.get("elements", []):
            eid, name, f = e.get("id", f"{bid}:{e.get('name')}"), e.get("name"), fill(e)
            if f is None:
                if e.get("source") in ("bring", "other") and e.get("by"):
                    t("M-1", eid, f"'{name}' is brought by '{m.name(e['by'])}', and what fills it for them is not said: a box, a tank, or outside", sk)
                continue
            if f[0] == "bad":
                t("M-1", eid, f"'{name}' has a fills that is not exactly one of box, tank, outside", sk)
            elif f[1] not in {"box": m.box, "tank": m.master, "outside": m.outs}[f[0]] and "fills" in e:
                t("M-1", eid, f"'{name}' is filled by {f[0]} '{f[1]}', which is not in the map", sk)
            elif f[0] == "box":
                feeds.setdefault(f[1], (name, bid, eid))
    for mid, md in m.master.items():                     # a tank's own source: the first load names an outside party
        s = (md.get("first_load") or {}).get("source")
        if s and (s.get("outside") if isinstance(s, dict) else s) not in m.outs:
            t("M-1", mid, f"master data '{mid}' has a first load whose source is not an outside party in the map: name one by its id")
    if m.events:                                         # with no event drawn, the one [Y-E] gap stands for all of these
        for xid, (name, bid, eid) in feeds.items():
            if not m.box[xid].get("elements") and xid not in m.resp:
                t("M-3", eid, f"'{name}' (box {bid}) traces back to box {xid}, which takes in nothing and which no event starts: the chain stops there", skip(xid))
        for b in m.in_order():
            if b.get("out") and not b.get("elements") and b["id"] not in m.resp:
                t("Y-9b", b["id"], f"box {b['id']} has outputs and takes in nothing, and no event starts it: a result from nothing", skip(b["id"]))
        closed = {b["id"] for b in m.boxes if b["id"] not in m.resp and
                  all(fill(e) is None or fill(e)[0] == "box" for e in b.get("elements", []))}   # no outside, tank or malformed fill anywhere in the box
        adj = defaultdict(set)
        for b in m.boxes:
            if b["id"] not in closed:
                continue
            for e in b.get("elements", []):
                f = fill(e)
                if f and f[0] == "box" and f[1] in closed:
                    adj[f[1]].add(b["id"])
        for comp in sccs(closed, adj):
            if len(comp) > 1 or comp[0] in adj.get(comp[0], ()):
                ids = sorted(comp, key=key)
                t("M-3", ids[0], f"closed cycle: boxes {', '.join(ids)} take their inputs only from each other, with no outside party and no event anywhere on it", any(skip(i) for i in ids))


def tank_name(m, tid):
    return m.tanks.get(tid, m.master.get(tid, {})).get("name", tid)


def tanks(m, v, skip):
    """Y-9c every declared tank (not master data, already checked elsewhere) has a box that writes it and one that reads it, unless shared_with
    names an outside party, in which case one side may be outside. Y-1 every element name and every tank a box uses is in the dictionary; a map
    with no dictionary at all pays one gap, not one per name."""
    writers, readers = defaultdict(set), defaultdict(set)
    for b in m.boxes:
        for tid in b.get("writes", []) or []:
            writers[tid].add(b["id"])
        for tid in b.get("keeps", []) or []:
            writers[tid].add(b["id"])
        for tid in b.get("reads", []) or []:
            readers[tid].add(b["id"])
        for e in b.get("elements", []):
            if e.get("source") == "master" and e.get("master"):
                readers[e["master"]].add(b["id"])
    for tid, t in m.tanks.items():
        has_w, has_r, shared = bool(writers.get(tid)), bool(readers.get(tid)), t.get("shared_with")
        if has_w and has_r:
            continue
        if shared and (has_w or has_r):
            continue
        if not has_w and not has_r:
            v("Y-9c", tid, f"tank '{tid}' has no box that writes it and none that reads it", "tank")
        elif not has_r:
            v("Y-9c", tid, f"tank '{tid}' is written and no box reads it, and it is not shared with an outside party", "tank")
        else:
            v("Y-9c", tid, f"tank '{tid}' is read and no box writes it, and it is not shared with an outside party", "tank")

    if not m.dictionary:
        v("Y-1", "map", "the map has no dictionary: names are repeated per box and none is defined once", "tank")
        return
    for b in m.in_order():
        bid = b["id"]
        sk = skip(bid)
        for e in b.get("elements", []):
            nm = e.get("name")
            if nm and nm not in m.dictionary:
                v("Y-1", e.get("id", f"{bid}:{nm}"), f"'{nm}' is not in the dictionary", "tank", sk)
        used_tanks = set(b.get("writes", []) or []) | set(b.get("reads", []) or []) | set(b.get("keeps", []) or [])
        used_tanks |= {e["master"] for e in b.get("elements", []) if e.get("source") == "master" and e.get("master")}
        for tid in used_tanks:
            if tid not in m.dictionary and tank_name(m, tid) not in m.dictionary:
                v("Y-1", tid, f"tank '{tid}' is not in the dictionary", "tank", sk)


def ghosts(m, v, skip):
    """Y-2, Y-7 every dictionary entry is used: by a box element, a tank, an entity attribute, or as part_of of a used entry. One not used anywhere
    is a ghost, a proposed cut."""
    entries = {str(e.get("name", "")).strip(): e for e in (m.d.get("dictionary") or []) if isinstance(e, dict) and e.get("name")}
    used = set()
    for b in m.boxes:
        for e in b.get("elements", []):
            if e.get("name"):
                used.add(e["name"])
        for tid in set(b.get("writes", []) or []) | set(b.get("reads", []) or []) | set(b.get("keeps", []) or []):
            used.add(tid)
            used.add(tank_name(m, tid))
        for e in b.get("elements", []):
            if e.get("source") == "master" and e.get("master"):
                used.add(e["master"])
                used.add(tank_name(m, e["master"]))
    for en in m.d.get("entities") or []:
        used.update(en.get("attributes") or [])
    changed = True
    while changed:
        changed = False
        for name, e in entries.items():
            if name in used:
                continue
            po = str(e.get("part_of") or "").strip()
            if po and po in used:
                used.add(name)
                changed = True
    for name in entries:
        if name not in used:
            msg = f"dictionary entry '{name}' is used by no box, tank or entity attribute, and is not part_of a used entry: a ghost, a proposed cut"
            v("Y-2", name, msg, "tank")
            v("Y-7", name, msg, "tank")


def things(m, v, skip):
    """Y-8 every non-master tank holds an entity or a link between two entities that exist; every entity has a tank."""
    ents = {e["id"] for e in (m.d.get("entities") or []) if isinstance(e, dict) and e.get("id")}
    held = set()
    for tid, t in m.tanks.items():
        holds = t.get("holds")
        if holds in (None, "master"):
            continue
        if isinstance(holds, str) and holds.startswith("link:"):
            parts = holds[5:].split("-")
            if len(parts) == 2 and all(p in ents for p in parts):
                held.update(parts)
            else:
                v("Y-8", tid, f"tank '{tid}' holds a link '{holds}' naming an entity that is not in the map", "thing")
        elif holds in ents:
            held.add(holds)
        else:
            v("Y-8", tid, f"tank '{tid}' holds '{holds}', which is not an entity or a link to two entities in the map", "thing")
    for eid in ents:
        if eid not in held:
            v("Y-8", eid, f"entity '{eid}' has no tank that holds it", "thing")
    for en in m.d.get("entities") or []:
        eid = en.get("id", "?")
        for a in en.get("attributes") or []:
            if a not in m.dictionary:
                v("Y-10", eid, f"entity '{eid}' attribute '{a}' is not in the dictionary", "thing")


def _norm(s):
    s = re.sub(r"\s+", "", str(s).lower())
    return s[:-1] if s.endswith("s") else s


def naming(m, v, skip):
    """Y-9 one name for one thing: an element name that differs from a dictionary name only by case, spacing or a plural 's' is a gap naming both."""
    by_norm = defaultdict(set)
    for dn in m.dictionary:
        by_norm[_norm(dn)].add(dn)
    seen = set()
    for b in m.boxes:
        for e in b.get("elements", []):
            nm = e.get("name")
            if not nm or nm in seen:
                continue
            for dn in by_norm.get(_norm(nm), ()):
                if dn != nm:
                    seen.add(nm)
                    v("Y-9", nm, f"'{nm}' and '{dn}' name the same thing, spelled differently: one dictionary entry, not two names", "thing")


def attrs_rw(m, v, skip):
    """Y-12 every entity attribute is set by some box and read by some box; one set and never read is the upload nobody checks."""
    sets, reads = set(), set()
    for b in m.boxes:
        for e in b.get("elements", []):
            if e.get("sets"):
                sets.add(e["sets"])
            if e.get("reads_attr"):
                reads.add(e["reads_attr"])
    for en in m.d.get("entities") or []:
        eid = en.get("id", "?")
        for a in en.get("attributes") or []:
            key = f"{eid}.{a}"
            if key not in sets:
                v("Y-12", eid, f"entity '{eid}' attribute '{a}' is never set by any box", "thing")
            elif key not in reads:
                v("Y-12", eid, f"entity '{eid}' attribute '{a}' is set and never read: the upload nobody checks", "thing")


def grid_data(m):
    """The CRUD grid: for each entity, the letters (C R U D) each role's boxes actually give it. C-1's facts, shared with out_grid."""
    ents = m.d.get("entities") or []
    eids = {en.get("id") for en in ents}
    actual = {en.get("id"): defaultdict(set) for en in ents}
    roles = {b.get("person") for b in m.boxes if b.get("person")}
    for en in ents:
        roles |= set((en.get("roles") or {}).keys())
    for b in m.boxes:
        role = b.get("person")
        if not role:
            continue
        for eid in b.get("creates") or []:
            if eid in eids:
                actual[eid][role].add("C")
        for eid in b.get("ends") or []:
            if eid in eids:
                actual[eid][role].add("D")
        for e in b.get("elements", []):
            s = e.get("sets")
            if isinstance(s, str) and "." in s and s.split(".", 1)[0] in eids:
                actual[s.split(".", 1)[0]][role].add("U")
            ra = e.get("reads_attr")
            if isinstance(ra, str) and "." in ra and ra.split(".", 1)[0] in eids:
                actual[ra.split(".", 1)[0]][role].add("R")
        for tid in b.get("reads") or []:
            t = m.tanks.get(tid)
            holds = t.get("holds") if t else None
            if holds in eids:
                actual[holds][role].add("R")
    return ents, sorted(roles), actual


def roles_grid(m, v, skip):
    """C-1 the grid of roles by things: a role may do a letter 'roles' allows and no box does it is a gap; a box does a
    letter 'roles' does not allow it (only when the entity declares roles at all) is a gap; an entity no role can read
    is a gap. A role that touches no entity at all is a question for the owner, not a gap."""
    ents, roles, actual = grid_data(m)
    if not ents:
        return
    declared_roles = {r for en in ents for r in (en.get("roles") or {})}   # roles named only where 'roles' names them
    touched = {r: False for r in declared_roles}
    for en in ents:
        eid = en.get("id", "?")
        declared = en.get("roles") if isinstance(en.get("roles"), dict) else None
        can_read = False
        for role in roles:
            have = actual[eid].get(role, set())
            if role in touched and have:
                touched[role] = True
            if "R" in have:
                can_read = True
            want = set(declared.get(role, "")) if declared is not None else set()
            if declared is not None:
                for letter in sorted(want - have):
                    v("C-1", eid, f"entity '{eid}' role '{role}' may {letter} it, and no box of that role does", "thing")
                for letter in sorted(have - want):
                    v("C-1", eid, f"entity '{eid}' role '{role}' does {letter} to it, which 'roles' does not allow", "thing")
        if not can_read:
            v("C-1", eid, f"entity '{eid}' can be read by no role", "thing")
    for role in sorted(declared_roles):
        if not touched[role]:
            m.drafts.append(f"[C-1] role '{role}' touches no entity")


def lifecycle(m, v, skip):
    """Y-11 some box creates each entity and each link, and some box ends it. never_ends with a reason answers the ends half: a question for the
    owner, not a gap. A link needs a box that creates or ends either end."""
    creates, ends = set(), set()
    for b in m.boxes:
        creates.update(b.get("creates") or [])
        ends.update(b.get("ends") or [])
    for en in m.d.get("entities") or []:
        eid = en.get("id", "?")
        if eid not in creates:
            v("Y-11", eid, f"entity '{eid}' is never created: no box names it in 'creates'", "thing")
        ne = en.get("never_ends")
        if isinstance(ne, dict) and ne.get("held") == "not needed" and (ne.get("reason") or "").strip():
            m.drafts.append(f"[Y-11] entity '{eid}' never ends: {ne['reason'].strip()}")
        elif eid not in ends:
            v("Y-11", eid, f"entity '{eid}' is never ended: no box names it in 'ends', and never_ends is not set", "thing")
        for ln in en.get("links") or []:
            to = ln.get("to")
            if to and not ({eid, to} & (creates | ends)):
                v("Y-11", eid, f"link '{eid}'-'{to}' has no box that creates or ends either end", "thing")


def box_outs(b):
    return {x.get("result") for x in b.get("out", [])} | {x.get("label") for x in b.get("out", []) if x.get("label")}


def states(m, v, skip):
    """Y-14 every state but the first is reached by some move; every move's by is a box or an event in the map.
    Y-15 every move's effect is an output of its box, or of the event's response boxes. Y-13 every entity with states
    has moves; every box named in a move exists; a decision box with more than one output label moves some state,
    unless it says why not (moves_no_state). With no entity in the map having states, Y-13 says nothing."""
    moved_boxes = set()
    any_states = any((en.get("states") or []) for en in m.d.get("entities") or [])
    for en in m.d.get("entities") or []:
        eid = en.get("id", "?")
        sts = en.get("states") or []
        moves = en.get("moves") or []
        if sts and not moves:
            v("Y-13", eid, f"entity '{eid}' has states and no moves", "thing")
        reached = {mv.get("to") for mv in moves}
        for i, st in enumerate(sts):
            if i > 0 and st.get("code") not in reached:
                v("Y-14", eid, f"entity '{eid}' state {st.get('code')} '{st.get('name')}' is reached by no move", "thing")
        for mv in moves:
            by, frm, to, effect = str(mv.get("by") or ""), mv.get("from"), mv.get("to"), mv.get("effect")
            if by.startswith("event:"):
                evid = by[6:]
                ev = next((e for e in m.events if str(e.get("id")) == evid), None)
                if ev is None:
                    v("Y-14", eid, f"entity '{eid}' move {frm}->{to} is by '{by}', which is no box and no event in the map", "thing")
                else:
                    outs = set().union(*(box_outs(m.box[r]) for r in ev.get("responses") or [] if r in m.box)) if ev.get("responses") else set()
                    if effect not in outs:
                        v("Y-15", eid, f"entity '{eid}' move {frm}->{to} effect '{effect}' is not an output of event '{evid}''s response box(es)", "thing")
            elif by in m.box:
                moved_boxes.add(by)
                if effect not in box_outs(m.box[by]):
                    v("Y-15", eid, f"entity '{eid}' move {frm}->{to} effect '{effect}' is not an output of box '{by}'", "thing")
            else:
                v("Y-14", eid, f"entity '{eid}' move {frm}->{to} is by '{by}', which is no box and no event in the map", "thing")
                v("Y-13", eid, f"entity '{eid}' move names box '{by}', which is not in the map", "thing")
    if any_states:
        for b in m.boxes:
            if b.get("kind") == "decision" and len({x.get("label") for x in b.get("out", []) if x.get("label")}) > 1:
                if b["id"] not in moved_boxes and not str(b.get("moves_no_state", "")).strip():
                    v("Y-13", b["id"], f"box '{b['id']}' is kind 'decision' with more than one output label, and moves no entity's state", "thing")


# ------------------------------------------------------------------ the owner's pile: classes (spec.md "The owner's pile")
CAP = 12                                                 # open classes shown; a map may set class_cap
SETTLE = {"outcome": "write the outcome number: metric, unit, baseline, target", "people": "list the people who use the product",
          "product": "answer it for the product, or 'not needed' with the reason", "subject": "answer it for the product, or 'not needed' with the reason",
          "entity": "give the main thing its screen, its homes and who sees what", "prd": "point the requirement at a box, or the owner rules it out",
          "stage": "give the stage its why, its owner, what opens and closes it, or cut it", "time": "give the stage its five time answers, or 'not needed' with the reason",
          "box": "put the box in a listed stage, with a listed person", "answer": "answer it from the PRD, or 'not needed' with the reason",
          "screen": "name the screen on each box and element, or cut the screen", "flow": "give the box a result and a receiver, or cut it",
          "master": "give the master data its keeper, source, key and a box that keeps it, or cut it", "element": "say how the element gets into the box and who brings it",
          "evidence": "say who checks the upload and where, or that it is not one", "track": "give the track a listed person and its seven answers",
          "measure": "say what the number counts, over what, when it is bad, and who sets it", "sheet": "write the step sheet line, or share the screen's sheet",
          "word": "rewrite the line until it passes the word, or cut it", "must-not": "name the box or screen that refuses it, and the owner's ruling",
          "Y-E": "draw the edge: list each outside party, each event it causes, and the box that answers it"}


def classes(g, m):
    """One line per class: (check id, or the old kind) x (the message with ids and names turned into X). Largest first, at most the cap.
    One set of things failing several checks the same way is one class, not one per check: group by the exact set of failing things."""
    cl = {}
    for kind, where, what in g:
        k = re.match(r"\[([A-Z][\w-]*)\]", what)
        shape = re.sub(r"'(?:[^']|'(?=\w))*'", "'X'", what)
        shape = re.sub(r"'X'(?:, 'X')+", "'X'", shape)              # a list of names is one shape, however long
        cl.setdefault((k.group(1) if k else kind, re.sub(r"\b\w*\d\w*(?:\.\w+)*\b", "X", shape)), []).append(where)
    by_things = {}                                        # group only when more than one thing shares the exact same set: one id alone proves nothing shared
    merged = []
    for (k, shape), ws in cl.items():
        things = frozenset(str(w) for w in ws)
        if len(things) > 1:
            by_things.setdefault(things, []).append((k, shape, ws))
        else:
            merged.append(([k], shape, ws))
    for things, grp in by_things.items():
        ks = sorted({k for k, _, _ in grp})
        ws = grp[0][2] if len(grp) == 1 else sorted(things, key=str)
        shape = grp[0][1] if len(grp) == 1 else "; ".join(dict.fromkeys(s for _, s, _ in grp))
        merged.append((ks, shape, ws))
    cap = m.d.get("class_cap") if isinstance(m.d.get("class_cap"), int) and m.d.get("class_cap") > 0 else CAP
    top = sorted(merged, key=lambda kv: -len(kv[2]))
    o = [f"Classes ({len(merged)} open, showing {min(cap, len(merged))}): the owner rules a class once, and the lines under it close"]
    for ks, shape, ws in top[:cap]:
        why = "; ".join(dict.fromkeys(SETTLE.get(k) or (f"make this true: {CHECKS[k]['rule']}" if k in CHECKS else "the owner rules once, and the map takes the ruling's id") for k in ks))
        o.append(f"  {'+'.join(ks):9s}{len(ws):5d}  {shape.split('] ', 1)[-1][:70]} | e.g. {', '.join(list(dict.fromkeys(map(str, ws)))[:3])} | settle it by: {why}")
    return o + ([f"  and {len(merged) - cap} more classes"] if len(merged) > cap else []) + [""]


# ------------------------------------------------------------------ the checks code can make (walk.md 4.4, 4.6, 4.7, 4.8)

def gaps(m):
    g = []
    m.skipped, m.drafts = 0, []
    sl = {str(x) for x in m.d.get("slice") or []}         # stage ids mapped in full; the rest of the product is not yet mapped

    def gap(kind, where, what, sliced=False):
        if sliced:                                        # a check the slice leaves out is counted, not raised
            m.skipped += 1
        else:
            g.append((kind, where, what))
    v2 = lambda cid, where, what, kind="edge", sliced=False: gap(kind, where, f"[{cid}] {what}", sliced)   # a gap from a v2 check starts with its id
    skip = lambda bid: bool(sl) and str(m.box.get(bid, {}).get("stage")) not in sl

    # the front door
    o = m.d.get("outcome") or {}
    if not all(str(o.get(k, "")).strip() for k in ("metric", "unit")) or not all(isinstance(o.get(k), (int, float)) for k in ("baseline", "target")):
        gap("outcome", "map", "no outcome number with a baseline and a target")
    if not m.people:
        gap("people", "map", "no person is listed")
    pq = m.d.get("product_questions") or {}
    for k in PRODUCT:                                    # the product-wide questions no box asks
        if ans({"answers": pq}, k) is None:
            gap("product", k, f"not answered for the product: {PRODUCT[k]}")
    for k in SUBJECTS:
        if ans({"answers": pq}, k) is None:
            gap("subject", k, f"not answered for the product: {SUBJECTS[k]}")
    ents = m.d.get("entities") or []
    d = ans({"answers": pq}, "dossier")
    if d and not d.startswith("not needed") and not ents:
        gap("entity", "map", "the dossier is answered and no main entity is listed")
    for en in ents:
        eid = en.get("id", "?")
        if en.get("screen") not in m.screens:
            gap("entity", eid, f"its screen '{en.get('screen')}' is not in the screen list")
        homes = en.get("homes")
        names = HOMES + [h for h in (homes if isinstance(homes, dict) and not nn(homes) else {}) if h not in HOMES]   # an entity may add homes of its own
        if lacks(homes, names):
            gap("entity", eid, "its dossier does not say where it keeps: " + ", ".join(lacks(homes, names)))
        if shaped(en.get("sees")) is None:
            gap("entity", eid, "who may see what of it is not said")
    for r in m.d.get("requirements", []):                # every requirement of the PRD reaches a box, or is ruled out
        if not r.get("boxes") and not r.get("ruled_out"):
            gap("prd", r.get("id", "?"), f"this PRD requirement reaches no box and no ruling drops it: {str(r.get('text', ''))[:80]}", bool(sl))
        for b in r.get("boxes", []):
            if b not in m.box:
                gap("prd", r.get("id", "?"), f"it points at box '{b}', which is not in the map")
    for s in m.stages:
        out = bool(sl) and s["id"] not in sl             # a stage outside the slice is not yet mapped
        if not str(s.get("why", "")).strip():
            gap("stage", s["id"], "the stage has no why: a stage nobody can give a reason for is a proposed cut", out)
        if lacks(s.get("time"), TIME):
            gap("time", s["id"], "the stage does not say: " + ", ".join(lacks(s.get("time"), TIME)), out)
        if not s.get("answers_for"):
            gap("stage", s["id"], "nobody answers for the stage closing")
        if not (s.get("starts") and s.get("closes")):
            gap("stage", s["id"], "what opens the stage, or what closes it, is not said")
        if not any(b.get("stage") == s["id"] for b in m.boxes):
            gap("stage", s["id"], "the stage holds no box", out)

    for s in m.stages:                                    # Y-L / I-1: what crosses a stage equals what crosses the boxes inside it
        out = bool(sl) and s["id"] not in sl
        sboxes = [b for b in m.boxes if b.get("stage") == s["id"]]
        sids = {b["id"] for b in sboxes}
        for x in s.get("in", []):
            if not any(x.get("element") in (e.get("name"), e.get("id")) for b in sboxes for e in b.get("elements", [])):
                v2("Y-L", s["id"], f"'{x.get('element')}' comes into the stage and no box uses it: a proposed cut", "level", out)
        for x in s.get("out", []):
            if not any(x.get("result") == o.get("result") for b in sboxes for o in b.get("out", [])):
                v2("Y-L", s["id"], f"'{x.get('result')}' is said to leave the stage and no box of the stage puts it out", "level", out)
        sout = {x.get("result") for x in s.get("out", [])}
        for b in sboxes:
            for o in b.get("out", []):
                # leaves only by a named crossing: a box of another stage, an outside party, or another stage; prose in "to" names none
                leaves = (o.get("to_box") and o["to_box"] not in sids) or (not o.get("to_box") and o.get("to") in ({x.get("id") for x in m.d.get("outside") or []} | {st["id"] for st in m.stages if st["id"] != s["id"]}))
                if leaves and o.get("result") not in sout:
                    v2("Y-L", b["id"], f"box {b['id']} sends '{o.get('result')}' out of the stage, and the stage's out does not name it", "level", out)

    f1_asked = any(ans(bb, "first") is not None or ans(bb, "control") is not None for bb in m.boxes)   # F-1: were the two new questions ever asked of this map?
    if m.boxes and not f1_asked:
        v2("F-1", "map", "no box says what must be true first or what rule controls it: the two questions were never asked", "box")

    for s in m.sheets:                                    # Y-4: a top-level step sheet belongs to a box
        bx = s.get("box")
        if bx not in m.box:
            v2("Y-4", bx or "?", f"step sheet names box '{bx}', which is not in the map", "sheet")

    used_master, used_screens, brought, used = set(), set(), defaultdict(list), defaultdict(list)
    used_screens |= {en.get("screen") for en in ents}
    kept = defaultdict(set)                              # master id -> the people whose boxes keep it current
    any_sheet_named = any(sheet_for(m, bb["id"]) for bb in m.boxes)   # Y-5 is asked only of a map where sheets exist
    for b in m.in_order():
        bid = b["id"]
        if m.stage_pos(b.get("stage")) == len(m.stages):
            gap("box", bid, f"its stage '{b.get('stage')}' is not in the list of stages")
        tool_box = b.get("person") in (None, "tool")
        if not tool_box and b["person"] not in m.people:
            gap("box", bid, f"its person '{b['person']}' is not in the list of people")
        for q in SEVEN:                                   # the box's own seven answers, starting with why
            if ans(b, q) is None and not (tool_box and q in ("who", "where")):
                gap("answer", bid, f"the box does not answer '{q.replace('_', ' ')}'" + (": a box with no why is a proposed cut" if q == "why" else ""))
        if f1_asked:                                       # F-1: two more of FRAM's six questions, once the map has started asking them
            for q, desc in (("first", "what must be true before the act"), ("control", "the rule it works by: who may do it and by which rule")):
                if ans(b, q) is None:
                    v2("F-1", bid, f"the box does not say {desc}", "box", skip(bid))
        if not tool_box:
            if not b.get("screen"):
                gap("screen", bid, "no screen where the person in the box uses its elements")
            elif b["screen"] not in m.screens:
                gap("screen", bid, f"its screen '{b['screen']}' is not in the screen list")
            else:
                used_screens.add(b["screen"])
        if not b.get("out"):
            if b.get("elements"):
                v2("Y-9a", bid, "nothing comes out of the box, so nothing uses its result: work that goes nowhere", "flow")
            else:
                gap("flow", bid, "nothing comes out of the box, so nothing uses its result")
        for k in b.get("keeps", []):
            if k not in m.master:
                gap("master", bid, f"it keeps master data '{k}', which is not in the master data list")
            else:
                kept[k].add(b.get("person"))
        for x in b.get("out", []):
            if not (x.get("to") or x.get("to_box")):
                gap("flow", bid, f"its result '{x.get('result')}' goes to nobody: a hand-off with no receiver")
            if x.get("to_box") and x["to_box"] not in m.box:
                gap("flow", bid, f"its result goes to box '{x['to_box']}', which is not in the map")
        for e in b.get("elements", []):
            eid, src = e.get("id", f"{bid}:{e.get('name')}"), e.get("source")
            used[e.get("name")].append(bid)
            if "upload" not in e and src in ("bring", "other") and re.search(r"photo|document|checklist|certificate|upload", str(e.get("name", "")), re.I):
                gap("evidence", eid, "it reads like an upload and does not say so: write upload true, with who checks it, or upload false")
            if e.get("upload"):                           # a photo, document or checklist a person uploads
                for f, ok in (("checked_by", m.people), ("checked_on", m.screens), ("set_on", m.screens)):
                    if e.get(f) not in ok:
                        gap("evidence", eid, f"an upload, and '{f}' is not a {'person' if f == 'checked_by' else 'screen'} in the map: {e.get(f)}")
                    elif f != "checked_by":
                        used_screens.add(e[f])
            if src not in SOURCES:
                gap("element", eid, f"how it gets into the box is not said (one of {', '.join(sorted(SOURCES))})"); continue
            if src in ("bring", "other"):
                by = e.get("by")
                if not by:
                    gap("element", eid, "nobody brings it")
                elif by not in m.people:
                    gap("element", eid, f"it is brought by '{by}', who is not in the list of people")
                else:
                    brought[e.get("name")].append((by, bid))
                if not e.get("screen"):
                    gap("screen", eid, "no screen it is brought on")
                elif e["screen"] not in m.screens:
                    gap("screen", eid, f"the screen it is brought on, '{e['screen']}', is not in the screen list")
                else:
                    used_screens.add(e["screen"])
                for q in SEVEN:
                    if ans(e, q) is None:
                        gap("answer", eid, f"the element does not answer '{q.replace('_', ' ')}'" + (": an element with no why is a proposed cut" if q == "why" else ""))
                if src == "bring" and by and not tool_box and by != b.get("person"):
                    gap("element", eid, "marked as brought by the person in the box, but another person is named; use source 'other'")
                if src == "other" and by and by == b.get("person"):
                    gap("element", eid, "marked as brought by another person, but it names the person in the box; use source 'bring'")
            if src == "master":
                if e.get("master") not in m.master:
                    gap("master", eid, f"it relies on master data '{e.get('master')}', which is not in the master data list")
                else:
                    used_master.add(e["master"])
            if src == "computed":
                if not e.get("from"):
                    gap("element", eid, "the tool works it out, and what it is computed from is not said")
                # Y-6 (Yourdon 14.3): a worked-out number uses only what its own box has: an element of the box, a tank or master data it reads, or a dictionary part of one
                own = {x.get(k) for x in b.get("elements", []) for k in ("name", "id")} | set(b.get("reads", [])) | {x.get("master") for x in b.get("elements", []) if x.get("master")}
                own |= {d.get("name") for d in m.d.get("dictionary") or [] if d.get("part_of") in own}
                for ref in e.get("from", []):
                    if ref in m.master:
                        used_master.add(ref)
                    if ref not in own and ref not in m.master:
                        v2("Y-6", eid, f"it is computed from '{ref}', which is no element of box {bid}, no tank or master data the box reads, and no dictionary part of one", "element")
            if src == "carried":
                fb = e.get("from_box")
                if fb not in m.box:
                    gap("element", eid, f"it is carried in from box '{fb}', which is not in the map")
                elif m.order[fb] >= m.order[bid]:
                    gap("flow", eid, f"it is carried in from box '{fb}', which comes later in the order of work")
        for t in b.get("tracks", []):
            tid = t.get("id", f"{bid}:track")
            if t.get("person") not in m.people:
                gap("track", tid, f"it is watched by '{t.get('person')}', who is not in the list of people")
            for q in SEVEN:
                if ans(t, q) is None:
                    gap("answer", tid, f"the thing tracked does not answer '{q.replace('_', ' ')}'" + (": a tracked number with no why is a proposed cut" if q == "why" else ""))
            ms = t.get("measure")
            if lacks(ms, MEASURE):
                gap("measure", tid, "the number watched does not say: " + ", ".join(lacks(ms, MEASURE)))
            if not nn(ms) and not (isinstance(ms, dict) and shaped(ms.get("bad_when")) and nn(ms.get("bad_when"))):   # a count only described has no threshold keeper
                sb = (ms or {}).get("set_by") if isinstance(ms, dict) else None
                if sb not in m.people and sb not in m.master:
                    gap("measure", tid, f"who sets its target or threshold (set_by) is not a person or master data in the map: {sb or 'not said'}")
                used_master.add(sb)
            if t.get("view") and t["view"] not in m.screens:
                gap("screen", tid, f"its view '{t['view']}' is not in the screen list")
            elif t.get("view"):
                used_screens.add(t["view"])
        sh = sheet_for(m, bid)
        opens = b.get("opens")
        if sh and opens:
            v2("Y-3", bid, "the box has a step sheet and is opened into smaller boxes ('opens'): never both", "sheet", skip(bid))
        if sh and any_sheet_named:                        # Y-5 (Yourdon 14.2): the sheet shows every input and its acts make every output
            lt = lambda k: str(((sh.get("lines") or {}).get(k) or {}).get("text", "")).lower()
            # sheets are prose: a name is shown when the text holds the whole name or one of its key words (five letters or more, outside brackets)
            keys = lambda nm: {w for w in re.findall(r"[a-z]{5,}", re.sub(r"\(.*?\)", " ", nm.lower())) if w not in ("which", "their", "there", "where", "about", "other", "after")}
            said = lambda nm, txt: nm.lower() in txt or any(re.search(r"\b" + w, txt) for w in keys(nm))
            miss_in = [x.get("name") for x in b.get("elements", []) if x.get("name") and not said(x["name"], lt("shows"))]
            miss_out = [x.get("result") for x in b.get("out", []) if x.get("result") and not said(x["result"], lt("next") + " " + lt("does"))]
            if miss_in:
                v2("Y-5", bid, f"the step sheet and the box do not match: shows nothing of {len(miss_in)} input(s): " + ", ".join(f"'{x}'" for x in miss_in), "sheet", skip(bid))
            if miss_out:
                v2("Y-5", bid, f"the step sheet and the box do not match: next/does make nothing of {len(miss_out)} result(s): " + ", ".join(f"'{x}'" for x in miss_out), "sheet", skip(bid))
        if not tool_box:
            if not sh:
                if not opens and not any(o.get("sheet") and o.get("screen") == b.get("screen") for o in m.boxes):   # boxes on one screen share its sheet
                    gap("sheet", bid, "no step sheet for its screen")
            else:
                for l in LINES:
                    if not ((sh.get("lines") or {}).get(l) or {}).get("text"):
                        gap("sheet", bid, f"the step sheet has no line '{l}'")
                for w in WORDS:
                    v = (sh.get("words") or {}).get(w)
                    if not isinstance(v, dict) or "pass" not in v:
                        gap("sheet", bid, f"the five-word test has no answer for '{w}'")
                    elif v["pass"] is False:
                        gap("word", bid, f"fails '{w}': {v.get('line', '')}")

    for name, who in brought.items():                    # one person brings an element
        if len({p for p, _ in who}) > 1:
            gap("element", name, "it is brought by more than one person: " + ", ".join(sorted({m.name(p) for p, _ in who})))
    for mid, md in m.master.items():                     # the master data list (walk.md 4.6)
        sysk = isinstance(md.get("keeper"), str) and md["keeper"].startswith("system:") and bool(md["keeper"][7:].strip())   # another system keeps it
        if md.get("keeper") not in m.people and not sysk:
            gap("master", mid, "nobody keeps it")
        if not md.get("screen"):
            if not sysk:
                gap("master", mid, "no screen it is kept on")
        elif md["screen"] not in m.screens:
            gap("master", mid, f"its screen '{md['screen']}' is not in the screen list")
        else:
            used_screens.add(md["screen"])
        fl = md.get("first_load") or {}
        if not all(fl.get(k) for k in ("who", "source", "check")):
            gap("master", mid, "its first load does not say who loads it, from what source, and how it is checked")
        if shaped(md.get("key")) is None:
            gap("master", mid, "what makes one row unique (key) is not said")
        cap = shaped(md.get("capture")) if not nn(md.get("capture")) else "form"   # a "not needed" capture has no kind to check
        cap = cap.strip() if isinstance(cap, str) else cap
        if cap is None or not re.fullmatch(r"form|upload|system:\S.*", cap):
            gap("master", mid, "capture is not 'form', 'upload' or 'system:<name>'")
        elif cap == "upload" and not md.get("row_holds"):
            gap("master", mid, "it is uploaded, and the columns of the upload (row_holds) are not said")
        if lacks(md.get("life"), LIFE) and not sysk:
            gap("master", mid, "its life does not say: " + ", ".join(lacks(md.get("life"), LIFE)))
        if md.get("keeper") in m.people and not (cap or "").startswith("system:") and md["keeper"] not in kept[mid]:
            gap("master", mid, "no box keeps it current whose person is its keeper: nothing in the walk lets the keeper save it", bool(sl))
        if not md.get("when_missing"):
            gap("master", mid, "what a box shows when it is missing is not said")
        if mid not in used_master:
            gap("master", mid, "no box reads it: a proposed cut", bool(sl))

    ups = defaultdict(list)                              # one capture surface per kind of master data that is uploaded
    for mid, md in m.master.items():
        if shaped(md.get("capture")) == "upload" and md.get("screen"):
            ups[md["screen"]].append(mid)
    on = defaultdict(list)                               # and one screen does not hold every list: Tvastra kept 54 on one
    for mid, md in m.master.items():
        if md.get("screen") and not (shaped(md.get("capture")) or "").startswith("system:") and not str(md.get("keeper", "")).startswith("system:"):
            on[md["screen"]].append(mid)
    for sid, mids in on.items():
        for mid in mids:
            if len(mids) > 1 and len(ups[sid]) < 2 and not str(m.master[mid].get("shares_screen", "")).strip():
                gap("master", mid, f"it is kept on one screen with {len(mids) - 1} other kind(s) of master data and does not say why (shares_screen)")
    for sid, mids in ups.items():
        if len(mids) > 1:
            gap("master", sid, "more than one kind of master data is uploaded on this one screen: " + ", ".join(mids) + ". Each kind needs its own capture surface")

    for sid in m.screens:                                # a screen that serves no box
        if sid not in used_screens:
            gap("screen", sid, "no box names this screen: a proposed cut")

    for pid in m.people:                                 # each person's flow (walk.md 4.8)
        rows = m.rows(pid)
        if not rows:
            gap("flow", pid, "their flow is empty: nothing in the map names them")
        elif all(k == "track" for k, _, _ in rows) and not m.people[pid].get("only_tracks"):
            gap("flow", pid, "they only track, and no ruling says that is intended (only_tracks)")
        for k, b, x in rows:
            if k == "act" and ans(x, "when") is None:
                gap("flow", pid, f"a break: they act in box {b['id']} and nothing says what tells them it has arrived")
            if k == "supply" and not b.get("out"):
                gap("flow", pid, f"a dead end: they supply '{x.get('name')}' to box {b['id']} and nothing shows what became of it")
        seen = defaultdict(list)
        for k, b, x in rows:
            if k == "supply":
                seen[x.get("name")].append(b["id"])
        for name, where in seen.items():
            if len(where) > 1:
                gap("flow", pid, f"they are asked for '{name}' in more than one box: {', '.join(where)}")

    for mn in m.d.get("must_not", []):                   # a rule nothing enforces
        if not mn.get("refused_at"):
            gap("must-not", mn.get("id", "?"), "no box or screen refuses it: a rule nothing enforces")
        for r in mn.get("refused_at", []):
            if r not in m.box and r not in m.screens:
                gap("must-not", mn.get("id", "?"), f"it is refused at '{r}', which is no box and no screen", bool(sl))
        if not mn.get("ruled_by"):
            gap("must-not", mn.get("id", "?"), "nobody ruled it: a draft for the owner")
    edge(m, v2, skip)
    trace(m, v2, skip)
    tanks(m, v2, skip)
    ghosts(m, v2, skip)
    things(m, v2, skip)
    naming(m, v2, skip)
    attrs_rw(m, v2, skip)
    lifecycle(m, v2, skip)
    states(m, v2, skip)
    roles_grid(m, v2, skip)
    return g


def size(m):
    return {"boxes": len(m.boxes), "elements": sum(len(b.get("elements", [])) for b in m.boxes), "screens": len(m.screens)}


# ------------------------------------------------------------------ the outputs, made from the map (outputs.md)

def a(holder, q):
    return ans(holder, q) or "OPEN"


def seven(holder, indent="  "):
    return "\n".join(f"{indent}- {q.replace('_', ' ')}: {a(holder, q)}" for q in SEVEN)


def out_boxes(m):
    o = ["# The boxes", "", "Made from `walk/map.json` by `walkmap.py build`. Do not edit: change the map and build again.", ""]
    for s in m.stages:
        o += [f"## Stage {s['id']}: {s.get('name', '')}", "",
              f"- Why this stage: {s.get('why', 'OPEN')}", f"- Who answers for it: {m.name(s.get('answers_for'))}", f"- Starts: {s.get('starts', 'OPEN')}", f"- Closes: {s.get('closes', 'OPEN')}",
              "- Comes in from outside: " + ("; ".join(f"{x.get('element')} (from {x.get('from', '?')})" for x in s.get("in", [])) or "nothing"),
              "- Goes out: " + ("; ".join(f"{x.get('result')} (to {x.get('to', '?')})" for x in s.get("out", [])) or "nothing"), ""]
        for b in [b for b in m.in_order() if b.get("stage") == s["id"]]:
            o += [f"### {b['id']} {m.name(b.get('person'))}: {b.get('act', '')}", "", f"Screen: {m.screen(b.get('screen')) or 'none (the tool does this alone)'}", "", "The box, in seven answers:", seven(b), ""]
            for label, src in (("What I bring", "bring"), ("What others bring me", "other")):
                es = [e for e in b.get("elements", []) if e.get("source") == src]
                if es:
                    o.append(f"**{label}**")
                    for e in es:
                        o += [f"- {e.get('id', '')} {e.get('name')} · brought by {m.name(e.get('by'))} on {m.screen(e.get('screen')) or 'OPEN'}", seven(e, "    ")]
                    o.append("")
            for label, src, f in (("The master data I rely on", "master", lambda e: f"{e.get('name')} · see master data {e.get('master')}"),
                                  ("What the tool works out", "computed", lambda e: f"{e.get('name')} · from {', '.join(e.get('from', [])) or 'OPEN'}"),
                                  ("What is carried in", "carried", lambda e: f"{e.get('name')} · from box {e.get('from_box')}")):
                es = [e for e in b.get("elements", []) if e.get("source") == src]
                if es:
                    o += [f"**{label}**"] + [f"- {e.get('id', '')} {f(e)}" for e in es] + [""]
            if b.get("tracks"):
                o.append("**Tracked in this box**")
                for t in b["tracks"]:
                    o += [f"- {t.get('id', '')} {m.name(t.get('person'))} watches: {t.get('what', '')} · on {m.screen(t.get('view')) or 'OPEN'}", seven(t, "    ")]
                o.append("")
            o += ["**What comes out**"] + [f"- {x.get('result')}" + (f" → box {x['to_box']}" if x.get("to_box") else f" → {x.get('to', 'OPEN')}") + (f" ({x['label']})" if x.get("label") else "") for x in b.get("out", [])] + [""]
    return "\n".join(o) + "\n"


def row_line(m, k, b, x):
    if k == "supply":
        return f"{x.get('id', '')} supply · box {b['id']} · {x.get('name')} · on {m.screen(x.get('screen')) or 'OPEN'} · when: {a(x, 'when')}"
    if k == "act":
        return f"{b['id']} act · {b.get('act', '')} · on {m.screen(b.get('screen')) or 'OPEN'} · when: {a(b, 'when')}"
    if k == "track":
        return f"{x.get('id', '')} track · box {b['id']} · {x.get('what', '')} · on {m.screen(x.get('view')) or 'OPEN'} · when: {a(x, 'when')}"
    return f"{x['id']} keep master data · {x.get('name')} · on {m.screen(x.get('screen')) or 'OPEN'}"


def waits(m, pid, b):
    on = sorted({m.name(e.get("by")) for e in b.get("elements", []) if e.get("source") == "other" and e.get("by") != pid})
    nxt = sorted({m.name(m.box[x["to_box"]].get("person")) for x in b.get("out", []) if x.get("to_box") in m.box and m.box[x["to_box"]].get("person") != pid})
    return on, nxt


def out_flows(m):
    o = ["# Each person's flow", "", "Pivoted from `walk/map.json` by `walkmap.py build`. Do not edit: change the map and build again.", ""]
    for pid, p in m.people.items():
        rows = m.rows(pid)
        o += [f"## {p.get('name', pid)}", "", f"Where they work: {p.get('context', 'OPEN')}", "", "**Everything they have to do, in order**"] + [f"{i}. {row_line(m, *r)}" for i, r in enumerate(rows, 1)] + [""]
        o.append("**Their home**")
        for label, kind in (("What I owe", "supply"), ("What waits for me", "act"), ("What I am watching", "track")):
            mine = [r for r in rows if r[0] == kind]
            o.append(f"- {label}: " + ("; ".join((r[2].get("name") or r[2].get("act") or r[2].get("what") or "") + f" (box {r[1]['id']})" for r in mine) or "nothing"))
        o += ["", "**What tells them**"] + [f"- {(r[2].get('id') or r[1]['id'])}: {a(r[2], 'when')}" for r in rows if r[0] != "keep"] + [""]
        o.append("**Who they wait on, and who waits on them**")
        for k, b, x in rows:
            if k == "act":
                on, nxt = waits(m, pid, b)
                o.append(f"- box {b['id']}: waits on {', '.join(on) or 'nobody'}; then {', '.join(nxt) or 'nobody'} waits on them")
        o += ["", "**Their walkthrough on first sign-in**: the list above, in order, and nothing else.", ""]
    return "\n".join(o) + "\n"


def out_stories(m):
    o = ["# User stories", "", "One per row of a person's flow, made from `walk/map.json`. A story adds no fact.", ""]
    for pid, p in m.people.items():
        o += [f"## {p.get('name', pid)}", ""]
        for k, b, x in m.rows(pid):
            if k == "keep":
                continue
            ident = x.get("id") or b["id"]
            what = {"supply": f"I bring {x.get('name')}", "act": f"I {b.get('act', '')}", "track": f"I watch {x.get('what', '')}"}[k]
            where = m.screen(x.get("screen") if k != "track" else x.get("view")) or "OPEN"
            o += [f"**{ident}** · {p.get('name', pid)} · {k}", f"As {p.get('name', pid)}, when {a(x, 'when')}, {what} on {where}, so that {a(x, 'why')}.", "Met when:",
                  f"- how: {a(x, 'how')}", f"- how much: {a(x, 'how_much')}"]
            if k == "act" and b.get("sheet"):
                ln = b["sheet"].get("lines", {})
                o += [f"- the screen shows: {(ln.get('shows') or {}).get('text', 'OPEN')}", f"- when it goes wrong: {(ln.get('wrong') or {}).get('text', 'OPEN')}", f"- after I act: {(ln.get('next') or {}).get('text', 'OPEN')}"]
            o.append("")
    return "\n".join(o) + "\n"


def out_screens(m):
    serves, users, does, shows = defaultdict(set), defaultdict(set), defaultdict(set), defaultdict(set)
    for b in m.boxes:
        if b.get("screen"):
            s = b["screen"]; serves[s].add(b["id"]); users[s].add(m.name(b.get("person"))); does[s].add(b.get("act", ""))
            shows[s] |= {e.get("name") for e in b.get("elements", [])}
        for e in b.get("elements", []):
            if e.get("source") in ("bring", "other") and e.get("screen"):
                s = e["screen"]; serves[s].add(b["id"]); users[s].add(m.name(e.get("by"))); does[s].add(f"bring {e.get('name')}")
        for t in b.get("tracks", []):
            if t.get("view"):
                s = t["view"]; serves[s].add(b["id"]); users[s].add(m.name(t.get("person"))); shows[s].add(t.get("what", ""))
    for mid, md in m.master.items():
        if md.get("screen"):
            if not str(md.get("keeper", "")).startswith("system:"):
                users[md["screen"]].add(m.name(md.get("keeper"))); does[md["screen"]].add(f"keep {md.get('name')}")
    o = ["# The screen list", "", "Made from `walk/map.json`. A screen that serves no box is a proposed cut.", "",
         "| Screen | Device | Why it exists (boxes) | Who uses it | What it does | What it shows |", "|---|---|---|---|---|---|"]
    j = lambda xs: "; ".join(sorted(x for x in xs if x)) or "nothing"
    for sid, s in m.screens.items():
        o.append(f"| {s.get('name', sid)} | {s.get('device', 'OPEN')} | {j(serves[sid]) if serves[sid] else 'NO BOX: proposed cut'} | {j(users[sid])} | {j(does[sid])} | {j(shows[sid])} |")
    for e in m.d.get("entities") or []:                  # one place for each main thing
        o += ["", f"## Dossier: {e.get('name', e.get('id'))}", "", f"- The one place: {m.screen(e.get('screen')) or 'OPEN'}"]
        o += [f"- {h.capitalize()}: {ans({'answers': e.get('homes') or {}}, h) or 'OPEN'}" for h in HOMES + [h for h in (e.get("homes") or {}) if h not in HOMES]]
        o.append(f"- Who may see what: {shaped(e.get('sees')) or 'OPEN'}")
    return "\n".join(o) + "\n"


def out_master(m):
    readers = defaultdict(set)
    for b in m.boxes:
        for e in b.get("elements", []):
            if e.get("source") == "master":
                readers[e.get("master")].add(b["id"])
            for ref in e.get("from", []) if e.get("source") == "computed" else []:
                readers[ref].add(b["id"])
    o = ["# The master data list", "", "Made from `walk/map.json`. Master data nothing reads is a proposed cut.", ""]
    for mid, md in m.master.items():
        fl = md.get("first_load") or {}
        o += [f"## {mid} {md.get('name', '')}", "", f"- What one row holds: {md.get('row_holds', 'OPEN')}", f"- Who keeps it: {m.name(md.get('keeper')) if md.get('keeper') else 'OPEN'}",
              f"- The screen it is kept on: {m.screen(md.get('screen')) or ('none: kept in another system' if str(md.get('keeper', '')).startswith('system:') else 'OPEN')}",
              f"- How it gets in: {shaped(md.get('capture')) or 'OPEN'} · one row is one: {shaped(md.get('key')) or 'OPEN'} · the columns: {md.get('row_holds', 'OPEN')}",
              "- Its life: " + ("not needed: kept in another system" if str(md.get("keeper", "")).startswith("system:") and not md.get("life") else " · ".join(f"{l.replace('_', ' ')}: {shaped((md.get('life') or {}).get(l)) or 'OPEN'}" for l in LIFE) if isinstance(md.get("life"), dict) and not nn(md["life"]) else shaped(md.get("life")) or "OPEN"),
              f"- The first load: {fl.get('who', 'OPEN')}, from {fl.get('source', 'OPEN')}, checked by {fl.get('check', 'OPEN')}",
              f"- Versions: {md.get('versions', 'each change is a new dated version; work done keeps the version it was computed with')}",
              f"- Used by: {', '.join(sorted(readers[mid], key=key)) or 'NO BOX: proposed cut'}", f"- When it is missing: {md.get('when_missing', 'OPEN')}", ""]
    if not m.master:
        o.append("None. No box computes from a rate, a list, a template or a limit.\n")
    return "\n".join(o) + "\n"


def by_stage(m, pid):
    """(stage, [(kind, box, row)]) for each stage in which a person has a row, in the order of work."""
    return [(s, rs) for s in m.stages if (rs := [r for r in m.rows(pid) if r[1] and r[1].get("stage") == s["id"]])]


def out_checklists(m):
    o = ["# A checklist for each person", "", "Made from `walk/map.json` by `walkmap.py build`. Do not edit: change the map and build again.", ""]
    for pid, p in m.people.items():
        o += [f"## {p.get('name', pid)}", ""]
        for s, rs in by_stage(m, pid):
            do = [f"- [ ] box {b['id']} · " + (f"bring {x.get('name')}" if k == "supply" else b.get("act", "")) for k, b, x in rs if k in ("supply", "act")]
            chk = [f"- [ ] box {b['id']} · {x.get('what', '')}" + (f" · bad when {shaped((x.get('measure') or {}).get('bad_when')) or 'OPEN'}" if isinstance(x.get("measure"), dict) and not nn(x["measure"]) else "") for k, b, x in rs if k == "track"]
            chk += [f"- [ ] box {b['id']} · {e.get('name')} uploaded by {m.name(e.get('by'))}, checked on {m.screen(e.get('checked_on')) or 'OPEN'}, whole set on {m.screen(e.get('set_on')) or 'OPEN'}" for b in m.in_order() if b.get("stage") == s["id"] for e in b.get("elements", []) if e.get("upload") and e.get("checked_by") == pid]
            for k, b, x in rs:                           # acting on someone else's input: check it
                if k == "act":
                    for e in b.get("elements", []):
                        if e.get("source") == "other" and e.get("by") != pid:
                            chk.append(f"- [ ] box {b['id']} · check {e.get('name')} brought by {m.name(e.get('by'))}")
                        elif e.get("source") == "carried" and e.get("from_box") in m.box:
                            chk.append(f"- [ ] box {b['id']} · check {e.get('name')} brought by {m.name(m.box[e['from_box']].get('person'))}")
            if not do and not chk:
                continue
            o += [f"### Stage {s['id']}: {s.get('name', '')}", ""]
            o += ["Do:"] + do + [""] if do else []
            o += ["Check:"] + chk + [""] if chk else []
        keeps = [x for k, _, x in m.rows(pid) if k == "keep"]
        if keeps:
            o += ["### Keeping master data current", ""] + [f"- [ ] {x['id']} {x.get('name')} · on {m.screen(x.get('screen')) or 'OPEN'}" for x in keeps] + [""]
    return "\n".join(o) + "\n"


def out_handoffs(m):
    o = ["# Hand-offs inside each stage", "", "Made from `walk/map.json` by `walkmap.py build`. Do not edit: change the map and build again.",
         "The last column marks a real hand-off (the person changes) apart from the same person, or the tool, carrying on.", ""]
    for s in m.stages:
        bs = [b for b in m.in_order() if b.get("stage") == s["id"]]
        if not bs:
            continue
        o += [f"## Stage {s['id']}: {s.get('name', '')}", "", "| Box | Who did it | What goes | To whom | To box | Kind |", "|---|---|---|---|---|---|"]
        for b in bs:
            for x in b.get("out", []):
                tb, me = x.get("to_box"), b.get("person")
                if tb in m.box:
                    them = m.box[tb].get("person")
                    to, kind = m.name(them), ("the tool carries on" if them in (None, "tool") else "same person carries on" if them == me else "hand-off: the person changes")
                else:
                    t = x.get("to")
                    st = next((z for z in m.stages if t == z["id"] and t not in m.people), None)
                    to, kind = (st.get("name") or st["id"]) if st else m.name(t) if t in m.people else t or "NOBODY", "leaves the stage"
                o.append(f"| {b['id']} | {m.name(me)} | {x.get('result', '')} | {to} | {tb or ''} | {kind} |")
        o.append("")
    return "\n".join(o) + "\n"


def out_readers(m):
    o = ["# Who reads what, stage by stage", "", "Made from the tracked rows of `walk/map.json` by `walkmap.py build`. An EMPTY cell is a stage nobody in that role watches.",
         "It counts track rows only: a person who reads a screen while acting is in `checklists.md`, not here.", "",
         "| Stage | " + " | ".join(p.get("name", pid) for pid, p in m.people.items()) + " |", "|---|" + "---|" * len(m.people)]
    for s in m.stages:
        cells = [", ".join(t.get("id") or b["id"] for b in m.in_order() if b.get("stage") == s["id"] for t in b.get("tracks", []) if t.get("person") == pid) or "EMPTY" for pid in m.people]
        o.append(f"| {s['id']} {s.get('name', '')} | " + " | ".join(cells) + " |")
    o.append("")
    who = lambda x: m.name(x) if x in m.people else m.master.get(x, {}).get("name", x)   # a person's name, or the master entry's
    for pid, p in m.people.items():
        o += [f"## {p.get('name', pid)}" + (" (only watches)" if p.get("only_tracks") else ""), ""]
        ts = [(b, t) for b in m.in_order() for t in b.get("tracks", []) if t.get("person") == pid]
        for b, t in ts:
            ms = t.get("measure") if isinstance(t.get("measure"), dict) else {}
            sb = ms.get("set_by") or (shaped(ms.get("bad_when")) if nn(ms.get("bad_when")) else None)
            o.append(f"- {t.get('id', '')} {t.get('what', '')} (box {b['id']}): " + ("not needed: " + str(ms.get("reason", "")) if nn(ms) else
                     f"counts {shaped(ms.get('counts')) or 'OPEN'} · over {shaped(ms.get('over')) or 'OPEN'} · bad when {shaped(ms.get('bad_when')) or 'OPEN'} · set by {who(sb) if sb else 'OPEN'} · records {shaped(ms.get('records')) or 'OPEN'}"))
        o += ["- watches nothing"] if not ts else []
        o.append("")
    return "\n".join(o) + "\n"


def out_must_not(m):
    o = ["# The must-not list", "", "Made from `walk/map.json`. A must-not that nothing refuses is a rule nothing enforces.", "",
         "| # | The product never | Why | Who ruled it | Where it is refused | What the screen says |", "|---|---|---|---|---|---|"]
    for mn in m.d.get("must_not", []):
        where = "; ".join(m.screen(r) if r in m.screens else f"box {r}" for r in mn.get("refused_at", [])) or "NOWHERE"
        o.append(f"| {mn.get('id', '')} | {mn.get('text', '')} | {mn.get('why', 'OPEN')} | {mn.get('ruled_by', 'DRAFT for the owner')} | {where} | {mn.get('screen_says', 'OPEN')} |")
    return "\n".join(o) + "\n"


def out_prd(m):
    """Text the PRD must add: every answer that came from a draft, or from nowhere. The owner rules on each."""
    o = ["# Text the PRD must add", "", "Made from `walk/map.json`: every answer whose source is a draft, or that names no source.",
         "These are drafts. The owner rules on each, and what he accepts goes into the PRD under its revision table.", ""]
    n = 0
    for s in m.stages:
        rows = []
        for b in [b for b in m.in_order() if b.get("stage") == s["id"]]:
            for h, ident in [(b, b["id"])] + [(e, e.get("id", b["id"])) for e in b.get("elements", [])] + [(t, t.get("id", b["id"])) for t in b.get("tracks", [])]:
                for q, v in (h.get("answers") or {}).items():
                    src = v.get("src", "") if isinstance(v, dict) else ""
                    if ans(h, q) and not str(src).startswith(("prd", "ruling")):
                        rows.append(f"- {ident} · {q.replace('_', ' ')} · {ans(h, q)}" + (f" ({src})" if src else " (no source)"))
        if rows:
            o += [f"## Stage {s['id']}: {s.get('name', '')}", ""] + rows + [""]
            n += len(rows)
    if not n:
        o.append("None. Every answer in the map comes from the PRD or from a ruling.\n")
    return "\n".join(o) + "\n"


def out_grid(m):
    """C-1 the grid of roles by things: one table, roles down the side, entities across the top, each cell the
    letters the boxes give that role, marked where it differs from what 'roles' says."""
    o = ["# The grid of roles by things", "", "Made from `walk/map.json` by `walkmap.py build`. Do not edit: change the map and build again.", ""]
    ents, roles, actual = grid_data(m)
    if not ents or not roles:
        return "\n".join(o + ["None: no entity or no role is in the map.\n"])
    o.append("| role | " + " | ".join(en.get("id", "?") for en in ents) + " |")
    o.append("|---|" + "---|" * len(ents))
    for role in roles:
        cells = []
        for en in ents:
            eid = en.get("id", "?")
            have = "".join(l for l in "CRUD" if l in actual[eid].get(role, set()))
            declared = en.get("roles") if isinstance(en.get("roles"), dict) else None
            mismatch = declared is not None and set(have) != set(declared.get(role, ""))
            cells.append((have + " *") if mismatch else have)
        o.append(f"| {m.name(role)} | " + " | ".join(cells) + " |")
    o += ["", "A blank cell means the role has nothing to do with the thing.", ""]
    return "\n".join(o)


def nid(x):
    return "n" + re.sub(r"\W", "_", str(x))


def lab(s):
    return str(s).replace('"', "'")


def chart_product(m):
    o = ["# The whole product", "", "```mermaid", "flowchart LR"]
    for s in m.stages:
        o.append(f'  {nid(s["id"])}["{lab(s["id"])} {lab(s.get("name", ""))}"]')
    for s in m.stages:
        for x in s.get("out", []):
            to = next((t for t in m.stages if x.get("to") in (t["id"], t.get("name"))), None)
            if to:
                o.append(f'  {nid(s["id"])} -->|{lab(x.get("result", ""))}| {nid(to["id"])}')
    return "\n".join(o + ["```", ""])


def box_node(m, b):
    text = f'{lab(b["id"])} {lab(m.name(b.get("person")))}: {lab(b.get("act", ""))}'
    if b.get("person") in (None, "tool"):
        return f'  {nid(b["id"])}(["{text}"])'
    return f'  {nid(b["id"])}{{"{text}"}}' if b.get("kind") == "decision" else f'  {nid(b["id"])}["{text}"]'


def chart_stage(m, s):
    bs = [b for b in m.in_order() if b.get("stage") == s["id"]]
    o = [f"# Stage {s['id']}: {s.get('name', '')}", "", "```mermaid", "flowchart LR"]
    for i, x in enumerate(s.get("in", [])):
        user = next((b for b in bs if any(x.get("element") in (e.get("name"), e.get("id")) for e in b.get("elements", []))), None)
        o.append(f'  in{i}[/"{lab(x.get("element"))}"/]' + (f" --> {nid(user['id'])}" if user else ""))
    o += [box_node(m, b) for b in bs]
    for b in bs:
        for i, x in enumerate(b.get("out", [])):
            if x.get("to_box") in m.box and m.box[x["to_box"]].get("stage") == s["id"]:
                o.append(f'  {nid(b["id"])} -->|{lab(x.get("label") or x.get("result", ""))}| {nid(x["to_box"])}')
            else:
                o.append(f'  {nid(b["id"])} -->|{lab(x.get("label") or x.get("result", ""))}| {nid(b["id"])}o{i}[/"to {lab(x.get("to") or x.get("to_box") or "OPEN")}"/]')
    return "\n".join(o + ["```", ""])


def chart_person(m, pid):
    rows = [r for r in m.rows(pid) if r[0] != "keep"]
    o = [f"# {m.name(pid)}: the flow that is theirs", "", "```mermaid", "flowchart TD"]
    prev = None
    for i, (k, b, x) in enumerate(rows):
        what = x.get("name") if k == "supply" else b.get("act") if k == "act" else x.get("what")
        shape = ('[/"{}"/]', '["{}"]', '(("{}"))')[("supply", "act", "track").index(k)]
        o.append(f"  r{i}" + shape.format(f"{lab(x.get('id') or b['id'])} {k}: {lab(what)}"))
        if prev is not None:
            o.append(f"  r{prev} --> r{i}")
        if k == "act":
            on, nxt = waits(m, pid, b)
            for j, w in enumerate(on):
                o.append(f'  w{i}_{j}["waits on {lab(w)}"] -.-> r{i}')
            for j, w in enumerate(nxt):
                o.append(f'  r{i} -.-> v{i}_{j}["{lab(w)} waits on them"]')
        prev = i
    return "\n".join(o + ["```", ""])


def outputs(m):
    out = {"boxes.md": out_boxes(m), "flows.md": out_flows(m), "stories.md": out_stories(m), "screens.md": out_screens(m),
           "master-data.md": out_master(m), "must-not.md": out_must_not(m), "checklists.md": out_checklists(m), "handoffs.md": out_handoffs(m), "readers.md": out_readers(m), "prd-additions.md": out_prd(m), "grid.md": out_grid(m), "charts/product.md": chart_product(m)}
    for s in m.stages:
        out[f"charts/stage-{re.sub(r'[^A-Za-z0-9]+', '-', str(s['id']))}.md"] = chart_stage(m, s)
    for pid in m.people:
        out[f"charts/person-{re.sub(r'[^A-Za-z0-9]+', '-', str(pid))}.md"] = chart_person(m, pid)
    return out


def load(spec):
    f = Path(spec).expanduser() / "walk" / "map.json"
    try:
        return Map(json.loads(f.read_text()))
    except (OSError, ValueError) as e:
        print(f"walkmap: cannot read {f}: {e}", file=sys.stderr)
        sys.exit(2)


def main(argv):
    if len(argv) < 2 or argv[0] not in ("check", "counts", "build"):
        print(__doc__)
        return 2
    m, walk = load(argv[1]), Path(argv[1]).expanduser() / "walk"
    g = gaps(m)
    if argv[0] == "check":
        if g:
            print("\n".join(classes(g, m)))
        for kind, where, what in [] if "--classes-only" in argv else g:
            print(f"GAP {kind:9s} {where}: {what}")
        print(f"{len(g)} gap(s)")
        for d in m.drafts:
            print(f"DRAFT {d}")
        if m.d.get("slice"):
            print(f"{m.skipped} check(s) not made because of the slice {m.d['slice']}: the walk is not done while a slice is set")
        return 1 if g else 0
    if argv[0] == "counts":
        by = defaultdict(int)
        for kind, _, _ in g:
            by[kind] += 1
        print(json.dumps({"size": size(m), "gaps": len(g), "outside_drafts": len(m.drafts), "by_kind": dict(sorted(by.items())), **({"not_checked_because_of_slice": m.skipped} if m.d.get("slice") else {})}, indent=1))
        return 0
    out = outputs(m)
    if "--check" in argv:
        stale = [k for k, v in out.items() if not (walk / k).is_file() or (walk / k).read_text() != v]
        stale += [str(p.relative_to(walk)) for p in (walk / "charts").glob("*.md") if str(p.relative_to(walk)) not in out] if (walk / "charts").is_dir() else []
        print("stale: " + ", ".join(stale) if stale else "up to date")
        return 1 if stale else 0
    (walk / "charts").mkdir(parents=True, exist_ok=True)
    for p in (walk / "charts").glob("*.md"):
        if str(p.relative_to(walk)) not in out:
            p.unlink()
    for k, v in out.items():
        (walk / k).write_text(v)
    print(f"wrote {len(out)} files under {walk}; {len(g)} gap(s) in the map")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
