#!/usr/bin/env python3
"""walkmap.py: a clean map has no gaps; each planted fault is found; the outputs follow the map.
Run: python3 skills/product-walk/tools/tests/test_walkmap.py"""
import copy, json, re, subprocess, sys, tempfile, unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "walkmap.py"
S = lambda t: {"text": t}
SEVEN = lambda **kw: {q: S(kw.get(q, f"{q} is said")) for q in ("why", "who", "what", "when", "where", "how", "how_much")}
BOXANS = lambda **kw: {**SEVEN(**kw), "first": S(kw.get("first", "first is said")), "control": S(kw.get("control", "control is said"))}
SHEET = {"lines": {l: {"text": f"{l} is said", "held": "yes"} for l in ("who_where", "brought", "shows", "says", "does", "taps", "next", "revision", "wrong")},
         "words": {w: {"pass": True, "line": ""} for w in ("lean", "simple", "elegant", "efficient", "thoughtful")}}

CLEAN = {
    "product": "expense approval",
    "outcome": {"metric": "days from claim to payment", "baseline": 14, "target": 4, "unit": "days"},
    "product_questions": {k: S(f"{k} is said") for k in ("record", "load", "adoption", "carry_over", "access", "offline", "privacy", "language", "waiting", "cost", "programme", "readers", "measures", "feeders", "dossier", "time", "evidence", "rules", "exits")},
    "people": [{"id": "employee", "name": "Employee", "context": "phone, anywhere"}, {"id": "manager", "name": "Manager", "context": "desk"},
               {"id": "clerk", "name": "Finance clerk", "context": "desk"}],
    "outside": [{"id": "o_merchant", "name": "Merchant", "kind": "organisation", "ruled_by": "R-12", "supplies": "receipt", "arrives": "paper or photo", "when_late_or_wrong": "the employee asks again"},
                {"id": "o_policy", "name": "Finance policy owner", "kind": "role", "ruled_by": "R-13", "supplies": "approval limits", "arrives": "a memo", "when_late_or_wrong": "the old limits stay"}],
    "events": [{"id": "ev1", "what": "a merchant gives the employee a receipt", "from": "o_merchant", "detected_by": "receipt photo", "responses": ["1.1"], "non_event": S("no claim is raised; nothing is held")},
               {"id": "ev2", "what": "finance reviews the limits", "from": "time", "schedule": "each April", "responses": ["1.0"]}],
    "screens": [{"id": "s_claim", "name": "New claim", "device": "phone"}, {"id": "s_approve", "name": "Approve claim", "device": "desk"},
                {"id": "s_limits", "name": "Approval limits", "device": "desk"}, {"id": "s_status", "name": "My claims", "device": "phone"}],
    "master_data": [{"id": "md_limits", "name": "Approval limits by grade", "row_holds": "grade, limit", "keeper": "clerk", "screen": "s_limits", "key": "grade", "capture": "form",
                     "life": {l: S(f"{l} is said") for l in ("approve", "applies_from", "in_flight", "correct", "renew", "retire")},
                     "first_load": {"who": "Finance clerk", "source": {"outside": "o_policy"}, "check": "finance head reads it back"}, "when_missing": "says limits are not loaded and who owes them"}],
    "must_not": [{"id": "N1", "text": "let a manager approve their own claim", "why": "self-approval", "ruled_by": "R-3", "refused_at": ["1.2"], "screen_says": "You cannot approve your own claim."}],
    "requirements": [{"id": "PRD-1", "text": "a manager approves each claim", "boxes": ["1.2"]}],
    "stages": [{"id": "1", "name": "Claim to approval", "why": "a claim is not paid until a manager has seen it", "answers_for": "clerk", "starts": "an employee raises a claim", "closes": "the claim is approved or returned",
                "time": {l: S(f"{l} is said") for l in ("start", "limit", "expected", "actual", "plan_set_by")},
                "in": [{"element": "receipt photo", "from": "the employee"}], "out": [{"result": "approved claim", "to": "payment"}]}],
    "entities": [{"id": "claim", "name": "Claim", "screen": "s_status", "homes": {h: S(f"{h} is said") for h in ("history", "issues", "documents", "compliance")}, "sees": S("sees is said")}],
    "tanks": [{"id": "t_claim", "name": "claim", "holds": "claim"}],
    "dictionary": [{"name": "receipt photo", "is": "a photo or paper of a merchant receipt"}, {"name": "amount", "is": "the claimed amount, in INR", "part_of": "t_claim"},
                   {"name": "claim", "is": "the claim record"}, {"name": "approval limit", "is": "the limit for the approver's grade, in INR"},
                   {"name": "over the limit", "is": "whether amount exceeds the approval limit, a boolean"}, {"name": "md_limits", "is": "approval limits by grade, master data"}],
    "boxes": [
        {"id": "1.1", "stage": "1", "person": "employee", "act": "raise the claim", "kind": "action", "screen": "s_claim", "answers": BOXANS(), "sheet": SHEET,
         "writes": ["t_claim"], "creates": ["claim"],
         "elements": [{"id": "1.1a", "name": "receipt photo", "source": "bring", "by": "employee", "screen": "s_claim", "answers": SEVEN(), "fills": {"outside": "o_merchant"},
                       "upload": True, "checked_by": "manager", "checked_on": "s_approve", "set_on": "s_status"},
                      {"id": "1.1b", "name": "amount", "source": "bring", "by": "employee", "screen": "s_claim", "answers": SEVEN(), "fills": {"outside": "o_merchant"}}],
         "tracks": [{"id": "1.1t", "person": "employee", "what": "where my claim stands", "view": "s_status", "answers": SEVEN(),
                   "measure": {"counts": S("claims raised, not yet approved"), "over": S("all claims this month"), "bad_when": S("older than 4 days"), "set_by": "manager", "records": S("the list on My claims")}}],
         "out": [{"result": "claim", "to_box": "1.2"}]},
        {"id": "1.2", "stage": "1", "person": "manager", "act": "approve or return the claim", "kind": "decision", "screen": "s_approve", "answers": BOXANS(), "sheet": SHEET,
         "reads": ["t_claim"], "ends": ["claim"],
         "elements": [{"id": "1.2a", "name": "claim", "source": "carried", "from_box": "1.1"},
                      {"id": "1.2b", "name": "approval limit", "source": "master", "master": "md_limits"},
                      {"id": "1.2c", "name": "over the limit", "source": "computed", "from": ["amount", "md_limits"]}],
         "out": [{"result": "approved claim", "to": "payment", "label": "approved"}, {"result": "returned claim", "to_box": "1.1", "label": "returned with reason"}]},
        {"id": "1.0", "stage": "1", "person": "clerk", "act": "keep the approval limits current", "kind": "action", "screen": "s_limits", "answers": BOXANS(), "sheet": SHEET,
         "keeps": ["md_limits"], "out": [{"result": "limits", "to_box": "1.2"}]},
    ],
}
for _b in CLEAN["boxes"]:                                   # a real sheet names what its box takes in and puts out (Y-5)
    if "sheet" in _b:
        _b["sheet"] = copy.deepcopy(SHEET)
        _b["sheet"]["lines"]["shows"]["text"] = "shows " + ", ".join(e["name"] for e in _b.get("elements", []))
        _b["sheet"]["lines"]["next"]["text"] = "then " + ", ".join(o["result"] for o in _b.get("out", []))


tbox = lambda bid, **kw: {"id": bid, "stage": "1", "person": "tool", "act": "x", "kind": "action", "answers": BOXANS(), **kw}


class WalkMap(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.spec = Path(self.tmp.name) / "specs" / "901-expenses"
        (self.spec / "walk").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, cmd, m=None, *more):
        if m is not None:
            (self.spec / "walk" / "map.json").write_text(json.dumps(m))
        r = subprocess.run([sys.executable, str(TOOL), cmd, str(self.spec), *more], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def planted(self, change, needle):
        m = copy.deepcopy(CLEAN)
        change(m)
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 1, out)
        self.assertIn(needle, out)

    def test_clean_map_has_no_gaps(self):
        rc, out = self.run_tool("check", CLEAN)
        self.assertEqual(rc, 0, out)

    def test_no_outcome(self):
        self.planted(lambda m: m.pop("outcome"), "no outcome number")

    def test_a_product_wide_question_left_open(self):
        self.planted(lambda m: m["product_questions"].pop("offline"), "offline: not answered for the product")
        m = copy.deepcopy(CLEAN)
        m["product_questions"]["offline"] = {"held": "not needed", "reason": "desk use only, always on the office network"}
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_prd_additions_list_what_has_no_prd_line(self):
        m = copy.deepcopy(CLEAN)
        m["boxes"][0]["answers"]["why"] = {"text": "claims must reach a manager", "src": "prd", "quote": "claims must reach a manager"}
        m["boxes"][0]["answers"]["when"] = {"text": "within one working day", "src": "draft:D4"}
        self.run_tool("build", m)
        text = (self.spec / "walk" / "prd-additions.md").read_text()
        self.assertIn("1.1 · when · within one working day (draft:D4)", text)
        self.assertNotIn("claims must reach a manager", text)

    def test_stage_with_no_why(self):
        self.planted(lambda m: m["stages"][0].pop("why"), "the stage has no why")

    def test_prd_requirement_that_reaches_no_box(self):
        self.planted(lambda m: m["requirements"].append({"id": "PRD-2", "text": "claims are paid weekly"}), "PRD-2: this PRD requirement reaches no box")
        self.planted(lambda m: m["requirements"][0].__setitem__("boxes", ["9.9"]), "points at box '9.9'")
        m = copy.deepcopy(CLEAN)
        m["requirements"].append({"id": "PRD-2", "text": "claims are paid weekly", "ruled_out": "R-7: payment stays outside the tool"})
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_box_with_no_why(self):
        self.planted(lambda m: m["boxes"][0]["answers"].pop("why"), "a box with no why is a proposed cut")

    def test_element_missing_one_of_seven(self):
        self.planted(lambda m: m["boxes"][0]["elements"][0]["answers"].pop("how_much"), "does not answer 'how much'")

    def test_not_needed_needs_a_reason(self):
        def f(m):
            m["boxes"][0]["elements"][0]["answers"]["how_much"] = {"held": "not needed"}
        self.planted(f, "does not answer 'how much'")
        m = copy.deepcopy(CLEAN)
        m["boxes"][0]["elements"][0]["answers"]["how_much"] = {"held": "not needed", "reason": "a photo has no amount"}
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_element_nobody_brings(self):
        self.planted(lambda m: m["boxes"][0]["elements"][0].pop("by"), "nobody brings it")

    def test_element_with_no_screen_to_bring_it_on(self):
        self.planted(lambda m: m["boxes"][0]["elements"][1].pop("screen"), "no screen it is brought on")

    def test_box_with_no_use_screen(self):
        self.planted(lambda m: m["boxes"][1].pop("screen"), "no screen where the person in the box uses its elements")

    def test_two_people_bring_one_element(self):
        def f(m):
            m["boxes"][1]["elements"].append({"id": "1.2d", "name": "amount", "source": "other", "by": "clerk", "screen": "s_approve", "answers": SEVEN()})
        self.planted(f, "brought by more than one person")

    def test_master_data_not_in_the_list(self):
        self.planted(lambda m: m["master_data"].clear(), "is not in the master data list")

    def test_computation_from_something_nobody_keeps(self):
        self.planted(lambda m: m["boxes"][1]["elements"][2].__setitem__("from", ["amount", "per-diem rate"]), "[Y-6] it is computed from 'per-diem rate', which is no element of box 1.2")

    def test_master_data_with_no_keeper_screen_or_first_load(self):
        self.planted(lambda m: m["master_data"][0].pop("keeper"), "nobody keeps it")
        self.planted(lambda m: m["master_data"][0].pop("screen"), "no screen it is kept on")
        self.planted(lambda m: m["master_data"][0].pop("first_load"), "its first load")

    def test_master_data_nothing_reads(self):
        def f(m):
            m["master_data"].append({**m["master_data"][0], "id": "md_rates", "name": "Per-diem rates"})
        self.planted(f, "md_rates: no box reads it")

    def test_screen_no_box_names(self):
        self.planted(lambda m: m["screens"].append({"id": "s_extra", "name": "Reports", "device": "desk"}), "s_extra: no box names this screen")

    def test_v2_Y_L_I_1_stage_in_no_box_uses(self):
        self.planted(lambda m: m["stages"][0]["in"].append({"element": "cost centre", "from": "finance"}), "[Y-L] 'cost centre' comes into the stage and no box uses it")

    def test_v2_Y_L_stage_out_no_box_puts_out(self):
        self.planted(lambda m: m["stages"][0]["out"].append({"result": "audit flag", "to": "audit"}), "[Y-L] 'audit flag' is said to leave the stage and no box of the stage puts it out")

    def test_v2_Y_L_box_leaves_stage_not_named(self):
        self.planted(lambda m: m["boxes"][1]["out"].append({"result": "escalation", "to": "o_policy"}), "[Y-L] box 1.2 sends 'escalation' out of the stage, and the stage's out does not name it")

    def test_v2_Y_L_free_text_to_does_not_leave_the_stage(self):
        # a real product writes "to" as prose ("the store's record", "View only"): that names no outside party and no other stage, so nothing leaves
        m = copy.deepcopy(CLEAN)
        m["boxes"][1]["out"].append({"result": "note", "to": "the store's record"})
        self.assertNotIn("[Y-L] box 1.2 sends 'note'", self.run_tool("check", m)[1])

    def test_box_with_nothing_coming_out(self):
        self.planted(lambda m: m["boxes"][1].pop("out"), "nothing comes out of the box")

    def test_carried_from_a_later_box(self):
        def f(m):
            m["boxes"][0]["elements"].append({"id": "1.1c", "name": "decision", "source": "carried", "from_box": "1.2"})
        self.planted(f, "which comes later in the order of work")

    def test_person_with_an_empty_flow(self):
        self.planted(lambda m: m["people"].append({"id": "auditor", "name": "Auditor"}), "auditor: their flow is empty")

    def test_person_who_only_tracks(self):
        def f(m):
            m["people"].append({"id": "head", "name": "Finance head"})
            m["boxes"][1]["tracks"] = [{"id": "1.2t", "person": "head", "what": "claims over the limit", "view": "s_status", "answers": SEVEN(), "measure": copy.deepcopy(CLEAN["boxes"][0]["tracks"][0]["measure"])}]
        self.planted(f, "head: they only track")
        m = copy.deepcopy(CLEAN)
        f(m)
        m["people"][-1]["only_tracks"] = "ruled: the finance head only watches"
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_break_in_a_flow(self):
        self.planted(lambda m: m["boxes"][1]["answers"].pop("when"), "a break: they act in box 1.2")

    def test_must_not_that_nothing_refuses(self):
        self.planted(lambda m: m["must_not"][0].__setitem__("refused_at", []), "a rule nothing enforces")

    def test_step_sheet_missing_a_line_and_failed_word(self):
        self.planted(lambda m: m["boxes"][0].__setitem__("sheet", {"lines": {}, "words": {}}), "the step sheet has no line 'wrong'")

        def f(m):
            m["boxes"][0]["sheet"] = copy.deepcopy(SHEET)
            m["boxes"][0]["sheet"]["words"]["simple"] = {"pass": False, "line": "two main acts"}
        self.planted(f, "fails 'simple': two main acts")

    def test_counts(self):
        rc, out = self.run_tool("counts", CLEAN)
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["size"], {"boxes": 3, "elements": 5, "screens": 4})

    def test_build_and_stale(self):
        rc, out = self.run_tool("build", CLEAN)
        self.assertEqual(rc, 0, out)
        walk = self.spec / "walk"
        for f in ("boxes.md", "flows.md", "stories.md", "screens.md", "master-data.md", "must-not.md", "prd-additions.md", "charts/product.md", "charts/stage-1.md", "charts/person-manager.md", "checklists.md", "handoffs.md", "readers.md"):
            self.assertTrue((walk / f).is_file(), f)
        self.assertIn("As Manager, when when is said, I approve or return the claim on Approve claim, so that why is said.", (walk / "stories.md").read_text())
        self.assertIn("What waits for me: approve or return the claim (box 1.2)", (walk / "flows.md").read_text())
        self.assertIn("returned with reason", (walk / "charts/stage-1.md").read_text())
        self.assertIn("flowchart", (walk / "charts/person-employee.md").read_text())
        self.assertEqual(self.run_tool("build", None, "--check")[0], 0)
        self.assertIn("box 1.1 · where my claim stands", (walk / "checklists.md").read_text())
        self.assertIn("| 1.2 | Manager | returned claim | Employee | 1.1 |", (walk / "handoffs.md").read_text())
        self.assertIn("| 1 Claim to approval | 1.1t | EMPTY | EMPTY |", (walk / "readers.md").read_text())
        self.assertIn("How it gets in: form · one row is one: grade", (walk / "master-data.md").read_text())
        (walk / "flows.md").write_text((walk / "flows.md").read_text() + "\nhand edit\n")      # an output edited by hand is caught
        rc, out = self.run_tool("build", None, "--check")
        self.assertEqual(rc, 1)
        self.assertIn("flows.md", out)

    def test_gap1_subject_left_open(self):
        for k in ("programme", "readers", "measures", "feeders", "dossier", "time", "evidence", "rules", "exits"):
            self.planted(lambda m, k=k: m["product_questions"].pop(k), f"subject   {k}: not answered")

    def test_gap2_reader_matrix_shows_an_empty_cell(self):
        self.run_tool("build", CLEAN)
        t = (self.spec / "walk" / "readers.md").read_text()
        self.assertIn("EMPTY", t)
        self.assertIn("counts claims raised, not yet approved · over all claims this month · bad when older than 4 days · set by Manager", t)

    def test_gap3_measure_without_definition_or_setter(self):
        self.planted(lambda m: m["boxes"][0]["tracks"][0].pop("measure"), "the number watched does not say: counts, over, bad_when, records")
        self.planted(lambda m: m["boxes"][0]["tracks"][0]["measure"].pop("bad_when"), "does not say: bad_when")
        self.planted(lambda m: m["boxes"][0]["tracks"][0]["measure"].__setitem__("set_by", "nobody"), "(set_by) is not a person or master data")

    def test_gap4_master_data_nobody_can_save_and_no_life(self):
        self.planted(lambda m: m["boxes"][2].pop("keeps"), "no box keeps it current whose person is its keeper")
        self.planted(lambda m: m["boxes"][2].__setitem__("keeps", ["md_nope"]), "keeps master data 'md_nope'")
        self.planted(lambda m: m["master_data"][0]["life"].pop("retire"), "its life does not say: retire")
        m = copy.deepcopy(CLEAN)
        m["boxes"][2].pop("keeps")
        m["master_data"][0]["capture"] = "system:HR feed"
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_gap5_master_data_key_and_capture(self):
        self.planted(lambda m: m["master_data"][0].pop("key"), "what makes one row unique (key) is not said")
        self.planted(lambda m: m["master_data"][0].pop("capture"), "capture is not 'form', 'upload' or 'system:<name>'")
        self.planted(lambda m: m["master_data"][0].__setitem__("capture", "paper"), "capture is not")
        def f(m):
            m["master_data"][0]["capture"] = "upload"
            m["master_data"][0].pop("row_holds")
        self.planted(f, "the columns of the upload (row_holds)")
        self.planted(lambda m: m["master_data"][0].__setitem__("capture", {"text": "paper"}), "capture is not")
        def g(m):
            m["master_data"][0]["capture"] = {"text": "upload"}
            m["master_data"][0].pop("row_holds")
        self.planted(g, "the columns of the upload (row_holds)")

    def test_gap5_two_uploads_on_one_screen(self):
        def f(m):
            m["master_data"][0]["capture"] = "upload"
            m["master_data"].append({**copy.deepcopy(m["master_data"][0]), "id": "md_rates", "name": "Rates"})
        self.planted(f, "more than one kind of master data is uploaded on this one screen")

    def test_gap5_two_kinds_on_one_screen_say_why(self):
        def f(m):
            m["master_data"].append({**copy.deepcopy(m["master_data"][0]), "id": "md_rates", "name": "Rates"})
        self.planted(f, "does not say why (shares_screen)")
        def g(m):
            f(m)
            for md in m["master_data"]:
                md["shares_screen"] = "two short lists the same clerk keeps"
        m = copy.deepcopy(CLEAN); g(m)
        self.assertNotIn("shares_screen", self.run_tool("check", m)[1])

    def test_gap6_dossier_answered_and_no_entity(self):
        self.run_tool("build", CLEAN)
        self.assertIn("## Dossier: ", (self.spec / "walk" / "screens.md").read_text())
        self.planted(lambda m: m.pop("entities"), "the dossier is answered and no main entity is listed")
        self.planted(lambda m: m["entities"][0]["homes"].pop("issues"), "does not say where it keeps: issues")
        self.planted(lambda m: m["entities"][0].pop("sees"), "who may see what of it is not said")
        self.planted(lambda m: m["entities"][0].__setitem__("screen", "s_none"), "its screen 's_none'")

    def test_gap7_stage_time(self):
        self.planted(lambda m: m["stages"][0].pop("time"), "the stage does not say: start, limit, expected, actual, plan_set_by")
        self.planted(lambda m: m["stages"][0]["time"].pop("limit"), "the stage does not say: limit")

    def test_gap8_handoff_with_no_receiver(self):
        self.planted(lambda m: m["boxes"][1]["out"].append({"result": "a note"}), "a hand-off with no receiver")
        self.run_tool("build", CLEAN)
        self.assertIn("| 1.1 | Employee | claim | Manager | 1.2 |", (self.spec / "walk" / "handoffs.md").read_text())

    def test_gap9_upload_with_no_checker(self):
        for f in ("checked_by", "checked_on", "set_on"):
            self.planted(lambda m, f=f: m["boxes"][0]["elements"][0].pop(f), f"'{f}'")

    def test_gap9_an_element_that_reads_like_an_upload_must_say_so(self):
        def f(m):
            for k in ("upload", "checked_by", "checked_on", "set_on"):
                m["boxes"][0]["elements"][0].pop(k)
        self.planted(f, "it reads like an upload and does not say so")

    def test_gap10_checklist_per_person(self):
        self.run_tool("build", CLEAN)
        t = (self.spec / "walk" / "checklists.md").read_text()
        self.assertIn("## Manager", t)
        self.assertIn("- [ ] box 1.2 · approve or return the claim", t)
        self.assertIn("receipt photo uploaded by Employee", t)
        self.assertIn("whole set on", t)
        for part in t.split("### ")[1:]:
            for head in ("Do:", "Check:"):
                if head in part:
                    self.assertTrue(part.split(head, 1)[1].lstrip("\n").startswith("- [ ]"), head)

    def test_gap13_not_needed(self):
        def f(m):
            m["product_questions"].update({k: {"held": "not needed", "reason": "small"} for k in ("programme", "readers", "measures", "feeders", "dossier", "time", "evidence", "rules", "exits")})
            m.pop("entities")
            md = m["master_data"][0]
            md.update(key={"held": "not needed", "reason": "one row"}, capture={"held": "not needed", "reason": "loaded by hand"}, life={"held": "not needed", "reason": "never changes"})
            m["stages"][0]["time"] = {"held": "not needed", "reason": "no clock"}
            m["boxes"][0]["tracks"][0]["measure"] = {"held": "not needed", "reason": "a plain list"}
            m["entities"] = [{"id": "claim", "name": "Claim", "screen": "s_status", "homes": {h: {"held": "not needed", "reason": "r"} for h in ("history", "issues", "documents", "compliance")}, "sees": {"held": "not needed", "reason": "r"}}]
        m = copy.deepcopy(CLEAN)
        f(m)
        self.assertEqual(self.run_tool("check", m), (0, "0 gap(s)\n"))
        bad = copy.deepcopy(m)                                                     # not needed with no reason is still a gap
        bad["product_questions"]["time"] = {"held": "not needed"}
        bad["master_data"][0]["key"] = {"held": "not needed"}
        bad["master_data"][0]["life"] = {"held": "not needed"}
        bad["stages"][0]["time"] = {"held": "not needed"}
        bad["boxes"][0]["tracks"][0]["measure"] = {"held": "not needed"}
        bad["entities"][0]["homes"]["history"] = {"held": "not needed"}
        bad["entities"][0]["sees"] = {"held": "not needed"}
        rc, out = self.run_tool("check", bad)
        self.assertEqual(rc, 1)
        for needle in ("subject   time", "what makes one row unique", "its life does not say", "the stage does not say", "the number watched does not say", "does not say where it keeps: history", "who may see what"):
            self.assertIn(needle, out)

    def test_the_eleven_subjects_and_nineteen_keys(self):
        self.assertEqual(len(CLEAN["product_questions"]), 19)
        m = copy.deepcopy(CLEAN)
        m["product_questions"].pop("rules"); m["product_questions"].pop("exits")
        rc, out = self.run_tool("check", m)
        self.assertIn("subject   rules: not answered", out)
        self.assertIn("subject   exits: not answered", out)
        m["product_questions"]["rules"] = {"held": "not needed", "reason": "one role, no overrides"}
        m["product_questions"]["exits"] = {"held": "not needed", "reason": "a claim is only paid or returned"}
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_itam_a_system_as_keeper(self):
        def f(m):
            md = m["master_data"][0]
            md["keeper"] = "system:HR feed"
            for k in ("screen", "life", "shares_screen"):
                md.pop(k, None)
            m["boxes"][2].pop("keeps")
        m = copy.deepcopy(CLEAN); f(m)
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 0, out)
        self.run_tool("build", m)
        t = (self.spec / "walk" / "master-data.md").read_text()
        self.assertIn("Who keeps it: HR feed", t)
        self.assertNotIn("None", t)
        self.planted(lambda m: (f(m), m["master_data"][0].pop("first_load")), "its first load")
        self.planted(lambda m: (f(m), m["master_data"][0].pop("key")), "what makes one row unique")
        self.planted(lambda m: (f(m), m["master_data"][0].pop("when_missing")), "what a box shows when it is missing")

    def test_itam_a_measure_with_no_threshold_needs_no_setter(self):
        def f(m):
            ms = m["boxes"][0]["tracks"][0]["measure"]
            ms["bad_when"] = {"held": "not needed", "reason": "only described, no limit"}
            ms.pop("set_by")
        m = copy.deepcopy(CLEAN); f(m)
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 0, out)
        self.run_tool("build", m)
        for f_ in ("readers.md", "checklists.md"):
            self.assertNotIn("None", (self.spec / "walk" / f_).read_text())
        self.assertIn("set by not needed: only described, no limit", (self.spec / "walk" / "readers.md").read_text())
        self.planted(lambda m: (f(m), m["boxes"][0]["tracks"][0]["measure"].__setitem__("bad_when", {"held": "not needed"})), "does not say: bad_when")
        m = copy.deepcopy(CLEAN); m["boxes"][0]["tracks"][0]["measure"].pop("bad_when")   # an open one prints OPEN, never None
        self.run_tool("build", m)
        self.assertNotIn("None", (self.spec / "walk" / "checklists.md").read_text())

    def test_itam_boxes_on_one_screen_share_one_sheet(self):
        def f(m):
            m["boxes"][2]["screen"] = "s_approve"
            m["screens"] = [s for s in m["screens"] if s["id"] != "s_limits"]
            m["master_data"][0]["screen"] = "s_approve"
            m["master_data"][0]["shares_screen"] = "the same screen"
            m["boxes"][2].pop("sheet")
        m = copy.deepcopy(CLEAN); f(m)
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 0, out)
        self.planted(lambda m: (f(m), m["boxes"][1].pop("sheet")), "no step sheet for its screen")

    def test_itam_a_slice(self):
        def f(m):
            m["slice"] = ["1"]
            m["stages"].append({"id": "2", "name": "Later stage", "answers_for": "clerk", "starts": "x", "closes": "y"})
            m["requirements"].append({"id": "PRD-2", "text": "something in a later stage"})
            m["master_data"].append({**copy.deepcopy(m["master_data"][0]), "id": "md_rates", "name": "Rates", "shares_screen": "x"})
            m["master_data"][0]["shares_screen"] = "x"
            m["must_not"].append({"id": "N2", "text": "later", "why": "w", "ruled_by": "R-1", "refused_at": ["2.1"]})
        m = copy.deepcopy(CLEAN); f(m)
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 0, out)
        self.assertIn("not made because of the slice", out)
        self.assertIn("the walk is not done while a slice is set", out)
        self.assertEqual(json.loads(self.run_tool("counts", m)[1])["not_checked_because_of_slice"], 7)
        m["slice"] = []                                  # no slice: each of them is a gap again
        rc, out = self.run_tool("check", m)
        for needle in ("2: the stage holds no box", "2: the stage has no why", "2: the stage does not say", "PRD-2", "md_rates: no box reads it", "N2: it is refused at '2.1'"):
            self.assertIn(needle, out)
        self.assertNotIn("slice", out)

    def test_itam_checklists_show_what_to_check_and_no_empty_heading(self):
        self.run_tool("build", CLEAN)
        t = (self.spec / "walk" / "checklists.md").read_text()
        self.assertIn("- [ ] box 1.2 · check claim brought by Employee", t)          # carried in from another person's box
        self.assertNotIn("None", t)
        m = copy.deepcopy(CLEAN)                          # an element another person brought, to a box that acts on it
        m["boxes"][1]["elements"].append({"id": "1.2d", "name": "reason", "source": "other", "by": "employee", "screen": "s_claim", "answers": SEVEN()})
        self.run_tool("build", m)
        t = (self.spec / "walk" / "checklists.md").read_text()
        self.assertIn("- [ ] box 1.2 · check reason brought by Employee", t)
        for part in t.split("\n### ")[1:]:
            for head in ("Do:", "Check:"):
                if head in part:
                    self.assertTrue(part.split(head, 1)[1].lstrip("\n").startswith("- [ ]"), head)

    def test_itam_handoffs_name_the_stage_skip_empty_stages_and_mark_the_real_handoff(self):
        m = copy.deepcopy(CLEAN)
        m["stages"].append({"id": "2", "name": "Payment", "why": "w", "answers_for": "clerk", "starts": "a", "closes": "b"})
        m["boxes"][1]["out"][0]["to"] = "2"
        self.run_tool("build", m)
        t = (self.spec / "walk" / "handoffs.md").read_text()
        self.assertIn("| 1.2 | Manager | approved claim | Payment |  | leaves the stage |", t)
        self.assertIn("| 1.2 | Manager | returned claim | Employee | 1.1 | hand-off: the person changes |", t)
        self.assertNotIn("## Stage 2", t)                                           # stage 2 holds no box
        m["boxes"].append({"id": "1.3", "stage": "1", "person": "manager", "act": "note it", "kind": "action", "screen": "s_approve", "answers": BOXANS(), "sheet": SHEET, "out": [{"result": "note", "to_box": "1.4"}]})
        m["boxes"].append({"id": "1.4", "stage": "1", "person": "manager", "act": "file it", "kind": "action", "screen": "s_approve", "answers": BOXANS(), "sheet": SHEET, "out": [{"result": "filed", "to_box": "1.4"}]})
        self.run_tool("build", m)
        self.assertIn("| 1.3 | Manager | note | Manager | 1.4 | same person carries on |", (self.spec / "walk" / "handoffs.md").read_text())

    def test_itam_readers_print_a_master_name_and_say_they_count_tracks_only(self):
        m = copy.deepcopy(CLEAN)
        m["boxes"][0]["tracks"][0]["measure"]["set_by"] = "md_limits"
        self.run_tool("build", m)
        t = (self.spec / "walk" / "readers.md").read_text()
        self.assertIn("set by Approval limits by grade", t)
        self.assertNotIn("set by md_limits", t)
        self.assertIn("counts track rows only", t)

    def test_itam_an_entity_may_list_more_homes_and_the_dossier_prints_them(self):
        m = copy.deepcopy(CLEAN)
        m["entities"][0]["homes"]["custody"] = S("custody is said")
        self.run_tool("build", m)
        self.assertIn("- Custody: custody is said", (self.spec / "walk" / "screens.md").read_text())
        self.assertEqual(self.run_tool("check", m)[0], 0)
        self.planted(lambda m: m["entities"][0]["homes"].__setitem__("custody", {}), "does not say where it keeps: custody")
        n = copy.deepcopy(CLEAN)
        n["entities"][0]["homes"]["compliance"] = {"held": "not needed", "reason": "no legal duty"}
        self.assertEqual(self.run_tool("check", n)[0], 0)

    # ---- v2: the edge and the event list (Yourdon, JESA ch. 18). Each planted fault names its check id first.
    def test_v2_Y_E_no_edge_is_one_gap_not_one_per_box(self):
        m = copy.deepcopy(CLEAN)
        m.pop("outside"), m.pop("events")
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 1, out)
        self.assertEqual(out.count("[Y-E] the map names no outside party and no event: the edge was never drawn"), 1, out)
        self.assertNotRegex(out, r"\[Y-E[1-6]\]")

    def test_v2_Y_E1_a_thing_that_comes_in_and_no_event_uses(self):
        def plant(m):
            m["boxes"].append(tbox("1.5", elements=[{"id": "1.5a", "name": "invoice", "source": "other", "by": "clerk", "screen": "s_claim", "answers": SEVEN(), "fills": {"outside": "o_merchant"}}], out=[{"result": "r", "to_box": "1.2"}]))
        self.planted(plant, "[Y-E1] 'invoice'")
        m = copy.deepcopy(CLEAN)
        plant(m)
        m["boxes"][0]["out"].append({"result": "r", "to_box": "1.5"})                 # an event's response leads to the box: it answers the event
        self.assertNotIn("[Y-E1]", self.run_tool("check", m)[1])

    def test_v2_Y_E2_a_thing_that_goes_out_and_no_event_asked_for(self):
        def plant(m):
            m["boxes"].append(tbox("1.5", elements=[{"id": "1.5a", "name": "claim", "source": "carried", "from_box": "1.1"}], out=[{"result": "paid claim", "to": "o_merchant"}]))
        self.planted(plant, "[Y-E2] box 1.5")
        m = copy.deepcopy(CLEAN)
        plant(m)
        m["boxes"][0]["out"].append({"result": "r", "to_box": "1.5"})
        self.assertNotIn("[Y-E2]", self.run_tool("check", m)[1])

    def test_v2_Y_E3_an_event_the_product_cannot_hear_of(self):
        self.planted(lambda m: m["events"][0].pop("detected_by"), "[Y-E3] event ev1")
        self.planted(lambda m: m["events"][0].__setitem__("detected_by", "a phone call"), "[Y-E3] event ev1")
        self.planted(lambda m: m["events"][1].pop("schedule"), "[Y-E3] event ev2")

    def test_v2_Y_E4_an_event_with_no_effect(self):
        self.planted(lambda m: m["events"][0].__setitem__("responses", []), "[Y-E4] event ev1")
        self.planted(lambda m: m["events"][0].__setitem__("responses", ["9.9"]), "[Y-E4] event ev1")
        def bare(m):
            m["boxes"].append(tbox("1.5"))
            m["events"].append({"id": "ev3", "what": "a clock strikes", "from": "time", "schedule": "daily", "responses": ["1.5"]})
        self.planted(bare, "[Y-E4] event ev3")

    def test_v2_Y_E5_an_outside_party_the_map_cannot_use(self):
        self.planted(lambda m: m["outside"][0].pop("kind"), "[Y-E5] outside party 'o_merchant'")
        self.planted(lambda m: m["outside"][0].__setitem__("kind", "person"), "[Y-E5] outside party 'o_merchant'")
        self.planted(lambda m: m["outside"][0].pop("name"), "[Y-E5] outside party 'o_merchant'")
        self.planted(lambda m: m["boxes"][0].__setitem__("person", "o_merchant"), "[Y-E5] box 1.1")
        self.planted(lambda m: m["events"][0].__setitem__("from", "o_ghost"), "[Y-E5] event ev1")

    def test_v2_Y_E6_a_party_who_fails_to_act(self):
        self.planted(lambda m: m["events"][0].pop("non_event"), "[Y-E6] event ev1")
        self.planted(lambda m: m["events"][0].__setitem__("non_event", {"held": "not needed"}), "[Y-E6] event ev1")
        m = copy.deepcopy(CLEAN)
        m["events"][0]["non_event"] = {"held": "not needed", "reason": "the claim is the employee's to raise"}
        self.assertEqual(self.run_tool("check", m)[0], 0)

    # ---- v2: tracing every input outward (2026-11-25), and Yourdon's black hole and spontaneous generation
    def test_v2_M_1_an_input_nothing_fills(self):
        self.planted(lambda m: m["boxes"][0]["elements"][1].pop("fills"), "[M-1] 'amount' is brought by 'Employee', and what fills it for them is not said: a box, a tank, or outside")
        self.planted(lambda m: m["boxes"][0]["elements"][1].__setitem__("fills", {"outside": "o_ghost"}), "[M-1] 'amount'")
        self.planted(lambda m: m["boxes"][0]["elements"][1].__setitem__("fills", {"box": "9.9"}), "[M-1] 'amount'")
        self.planted(lambda m: m["boxes"][0]["elements"][1].__setitem__("fills", {"tank": "md_ghost"}), "[M-1] 'amount'")
        self.planted(lambda m: m["boxes"][0]["elements"][1].__setitem__("fills", {"box": "1.2", "tank": "md_limits"}), "[M-1] 'amount'")
        m = copy.deepcopy(CLEAN)                                                       # the old source field still traces: carried and master need no fills
        self.assertNotIn("[M-1]", self.run_tool("check", m)[1])
        m["boxes"][0]["elements"][1]["fills"] = {"tank": "md_limits"}
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_v2_M_1_master_data_first_load_must_name_an_outside_party(self):
        self.planted(lambda m: m["master_data"][0]["first_load"].__setitem__("source", "the finance policy"), "[M-1] master data 'md_limits'")
        self.planted(lambda m: m["master_data"][0]["first_load"].__setitem__("source", {"outside": "o_ghost"}), "[M-1] master data 'md_limits'")
        m = copy.deepcopy(CLEAN)
        m["master_data"][0]["first_load"]["source"] = "o_policy"
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_v2_M_2_outside_needs_the_owner(self):
        for rb in ("draft:x", None):
            m = copy.deepcopy(CLEAN)
            m["outside"][0]["ruled_by"] = rb
            rc, out = self.run_tool("check", m)
            self.assertIn("[M-2] outside party 'o_merchant' is a draft: only the owner says what comes from outside", out)
            self.assertEqual(rc, 0, out)                                               # a draft is counted, not a gap
            self.assertEqual(json.loads(self.run_tool("counts")[1])["outside_drafts"], 1)
        rc, out = self.run_tool("check", CLEAN)
        self.assertNotIn("[M-2]", out)
        self.assertEqual(json.loads(self.run_tool("counts", CLEAN)[1])["outside_drafts"], 0)

    def test_v2_M_3_a_chain_that_ends_nowhere(self):
        def plant(m):
            m["boxes"].append(tbox("1.5", out=[{"result": "r", "to_box": "1.2"}]))
            m["boxes"][1]["elements"].append({"id": "1.2d", "name": "note", "source": "other", "by": "clerk", "screen": "s_claim", "answers": SEVEN(), "fills": {"box": "1.5"}})
        self.planted(plant, "[M-3] 'note' (box 1.2) traces back to box 1.5, which takes in nothing and which no event starts")
        m = copy.deepcopy(CLEAN)
        plant(m)
        m["events"][1]["responses"].append("1.5")                                      # an event starts the box: the chain ends there
        self.assertNotIn("[M-3]", self.run_tool("check", m)[1])
        n = copy.deepcopy(CLEAN)
        plant(n)
        n["slice"] = ["2"]                                                             # the chain leaves the slice: counted, not raised
        rc, out = self.run_tool("check", n)
        self.assertNotIn("[M-3]", out)
        self.assertIn("check(s) not made because of the slice", out)

    def test_v2_M_3_a_closed_cycle_is_a_gap(self):
        def plant(m):
            m["boxes"].append(tbox("1.6", elements=[{"id": "1.6a", "name": "back", "source": "carried", "from_box": "1.7"}], out=[{"result": "r", "to_box": "1.7"}]))
            m["boxes"].append(tbox("1.7", elements=[{"id": "1.7a", "name": "fwd", "source": "carried", "from_box": "1.6"}], out=[{"result": "r", "to_box": "1.6"}]))
        self.planted(plant, "[M-3] closed cycle: boxes 1.6, 1.7")

    def test_v2_M_3_a_return_of_work_is_a_cycle_not_an_error(self):
        m = copy.deepcopy(CLEAN)                                                       # 1.1 takes the returned claim from 1.2, which takes the claim from 1.1: a cycle
        m["boxes"][0]["elements"].append({"id": "1.1c", "name": "returned claim", "source": "other", "by": "manager", "screen": "s_claim", "answers": SEVEN(), "fills": {"box": "1.2"}})
        m["boxes"].append(tbox("1.5", out=[{"result": "r", "to_box": "1.1"}]))          # and a leaf feeds the cycle: the cycle must not hide it, nor be a gap itself
        m["boxes"][0]["elements"].append({"id": "1.1d", "name": "note", "source": "other", "by": "clerk", "screen": "s_claim", "answers": SEVEN(), "fills": {"box": "1.5"}})
        rc, out = self.run_tool("check", m)
        self.assertEqual(out.count("[M-3]"), 1, out)
        self.assertIn("[M-3] 'note'", out)

    def test_v2_M_3_the_trace_is_fast_on_a_big_map(self):
        import time
        m = copy.deepcopy(CLEAN)
        m["boxes"] = [tbox("1.0", out=[{"result": "r", "to_box": "1.1"}])]            # a leaf at the head of a chain of 150 boxes
        for i in range(1, 151):
            m["boxes"].append(tbox(f"1.{i}", elements=[{"id": f"1.{i}{c}", "name": f"e{i}{c}", "source": "carried", "from_box": f"1.{i - 1}"} for c in "abc"], out=[{"result": "r", "to_box": f"1.{i + 1}"}]))
        m["events"][1]["responses"] = ["1.1"]
        t0 = time.time()
        rc, out = self.run_tool("check", m)
        self.assertIn("[M-3]", out)
        self.assertLess(time.time() - t0, 1.0)

    def test_v2_Y_9a_work_that_goes_nowhere_is_one_gap_with_its_id(self):
        m = copy.deepcopy(CLEAN)
        m["boxes"][1]["out"] = []
        rc, out = self.run_tool("check", m)
        self.assertIn("[Y-9a] nothing comes out of the box", out)
        self.assertEqual(len([l for l in out.splitlines() if "nothing comes out of the box" in l and " 1.2:" in l]), 1, out)

    def test_v2_Y_9b_a_result_from_nothing(self):
        def plant(m):
            m["boxes"].append(tbox("1.5", out=[{"result": "r", "to_box": "1.2"}]))
        self.planted(plant, "[Y-9b] box 1.5")
        m = copy.deepcopy(CLEAN)
        plant(m)
        m["events"][1]["responses"].append("1.5")
        self.assertNotIn("[Y-9b]", self.run_tool("check", m)[1])
        m = copy.deepcopy(CLEAN)
        plant(m)
        m.pop("outside"), m.pop("events")                                              # no event is drawn: the class is one gap, [Y-E], not one per box
        self.assertNotIn("[Y-9b]", self.run_tool("check", m)[1])

    # ---- the owner's pile: classes first, never more than the cap (spec.md "The owner's pile")
    def classes(self, out):
        """The class lines of a check run: those between the 'Classes' header and the blank line that ends the section."""
        ls = out.splitlines()
        i = next(k for k, l in enumerate(ls) if l.startswith("Classes"))
        return ls[i], [l for l in ls[i + 1:i + 1 + next((k for k, l in enumerate(ls[i + 1:]) if not l.strip()), len(ls))]]

    def test_v2_class_cap(self):
        words = [a + b for a in "abcdef" for b in "ghijk"]                           # 30 requirements, no two of the same words: 30 classes
        m = copy.deepcopy(CLEAN)
        m["requirements"] = [{"id": f"PRD-{i}", "text": f"people want {w}", "boxes": []} for i, w in enumerate(words, 10)]
        rc, out = self.run_tool("check", m)
        head, ls = self.classes(out)
        self.assertEqual(rc, 1)
        self.assertEqual((len(ls) - 1, ls[-1]), (12, "  and 18 more classes"), out)
        self.assertIn("30 open", head)
        self.assertEqual(out.count("GAP prd"), 30)                                   # the lines are still all printed
        m["class_cap"] = 5
        ls = self.classes(self.run_tool("check", m)[1])[1]
        self.assertEqual((len(ls) - 1, ls[-1]), (5, "  and 25 more classes"))
        self.assertNotIn("GAP ", self.run_tool("check", m, "--classes-only")[1])    # --classes-only prints no lines

    def test_v2_class_is_one_check_on_one_kind_of_thing(self):
        m = copy.deepcopy(CLEAN)
        for i in range(5):
            m["boxes"][0]["elements"].append({"id": f"1.1x{i}", "name": f"thing {i}", "source": "bring", "by": "employee", "screen": "s_claim", "answers": SEVEN()})
            m["dictionary"].append({"name": f"thing {i}", "is": "a test element"})
        out = self.run_tool("check", m, "--classes-only")[1]
        ls = self.classes(out)[1]
        ls = [l for l in ls if "Y-5" not in l.split("  ")[1]]   # planting inputs in a box with a sheet also, rightly, raises Y-5: not the class under test
        self.assertEqual(len(ls), 1, out)
        self.assertRegex(ls[0], r"^  M-1 +5 .*e\.g\. 1\.1x0, 1\.1x1, 1\.1x2 .*settle it by: ")
        self.assertNotIn("1.1x3", ls[0])                                             # three examples only

    def test_v2_one_set_of_things_failing_several_checks_is_one_class(self):
        m = copy.deepcopy(CLEAN)
        for i in range(10):
            m["master_data"].append({"id": f"md_extra_{i}", "name": "x", "row_holds": "a", "capture": "form",
                                      "life": copy.deepcopy(CLEAN["master_data"][0]["life"]), "when_missing": "say it"})
        rc, out = self.run_tool("check", m, "--classes-only")
        self.assertEqual(rc, 1, out)
        ls = self.classes(out)[1]
        ls = [l for l in ls if "Y-5" not in l.split("  ")[1]]   # planting inputs in a box with a sheet also, rightly, raises Y-5: not the class under test
        self.assertEqual(len(ls), 1, out)                                            # 10 master entries x several checks each: one class, not several

    def test_v2_class_names_with_an_apostrophe_do_not_split_a_class(self):
        m = copy.deepcopy(CLEAN)                                                      # a real product's map has "Vendor's daily report": a name with a quote in it
        for i, n in enumerate(["Vendor's daily report", "Bank's slip", "plain"]):
            m["boxes"][0]["elements"].append({"id": f"1.1x{i}", "name": n, "source": "bring", "by": "employee", "screen": "s_claim", "answers": SEVEN()})
        ls = self.classes(self.run_tool("check", m, "--classes-only")[1])[1]
        ls = [l for l in ls if "Y-5" not in l.split("  ")[1]]   # planting inputs in a box with a sheet also, rightly, raises Y-5: not the class under test
        self.assertEqual(len(ls), 1, ls)

    def test_small_feature_pays_one_line(self):
        # The honest minimum for a small feature (two people, four boxes, no master data, no uploads, no tracks): one outside party and one event,
        # and each brought element says what fills it. An edge cannot be waived: a product always has someone outside, or a trigger. No v2 check asks for more.
        el = lambda i, n, **kw: [{"id": f"1.{i}a", "name": n, **kw}]
        m = {**copy.deepcopy(CLEAN), "master_data": [], "must_not": [], "requirements": [], "entities": [], "tanks": [],
             "stages": [{**CLEAN["stages"][0], "in": [{"element": "receipt", "from": "the employee"}], "out": [{"result": "approved claim", "to": "payment"}]}],
             "dictionary": [{"name": "receipt", "is": "a test element"}, {"name": "claim", "is": "the claim record"},
                            {"name": "returned claim", "is": "a test element"}, {"name": "fixed claim", "is": "a test element"}],
             "outside": [{"id": "o_merchant", "name": "Merchant", "kind": "organisation", "ruled_by": "R-1"}],
             "events": [{"id": "ev1", "what": "a receipt arrives", "from": "o_merchant", "detected_by": "receipt", "responses": ["1.1"], "non_event": S("nothing is raised")}],
             "boxes": [tbox("1.1", person="employee", elements=el(1, "receipt", source="bring", by="employee", fills={"outside": "o_merchant"}), out=[{"result": "claim", "to_box": "1.2"}]),
                       tbox("1.2", person="manager", elements=el(2, "claim", source="carried", from_box="1.1"), out=[{"result": "returned claim", "to_box": "1.3"}]),
                       tbox("1.3", person="employee", elements=el(3, "returned claim", source="carried", from_box="1.2"), out=[{"result": "fixed claim", "to_box": "1.4"}]),
                       tbox("1.4", person="manager", elements=el(4, "fixed claim", source="carried", from_box="1.3"), out=[{"result": "approved claim", "to": "payment"}])]}
        rc, out = self.run_tool("check", m, "--classes-only")
        self.assertNotRegex(out, r"\[(Y|M|F|I|C)-", out)
        self.assertNotRegex(out, r"(?m)^  (Y|M|F|I|C)-", out)
        n = copy.deepcopy(m)
        n["events"], n["outside"] = [], []                                           # take the one line away: the edge is a class of one
        self.assertRegex(self.run_tool("check", n, "--classes-only")[1], r"(?m)^  Y-E +1 ")

    def test_unreadable_map(self):
        (self.spec / "walk" / "map.json").write_text("{not json")
        self.assertEqual(self.run_tool("check")[0], 2)

    def test_v2_F_1_never_asked_is_one_line(self):
        def f(m):
            for b in m["boxes"]:
                b["answers"].pop("first", None)
                b["answers"].pop("control", None)
        m = copy.deepcopy(CLEAN)
        f(m)
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 1, out)
        self.assertIn("[F-1] no box says what must be true first or what rule controls it: the two questions were never asked", out)
        self.assertEqual(out.count("[F-1]"), 1, out)

    def test_v2_F_1_box_lacks_first(self):
        self.planted(lambda m: m["boxes"][0]["answers"].pop("first"), "[F-1] the box does not say what must be true before the act")

    def test_v2_F_1_box_lacks_control(self):
        self.planted(lambda m: m["boxes"][1]["answers"].pop("control"), "[F-1] the box does not say the rule it works by: who may do it and by which rule")

    def test_v2_F_1_not_needed_with_reason_is_an_answer(self):
        def f(m):
            m["boxes"][0]["answers"]["first"] = {"held": "not needed", "reason": "the box is always first"}
        m = copy.deepcopy(CLEAN)
        f(m)
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_v2_Y_9c_tank_only_written(self):
        def f(m):
            m["tanks"] = [{"id": "t_x", "name": "X tank", "holds": "claim"}]
            m["boxes"][0]["writes"] = ["t_x"]
        self.planted(f, "[Y-9c]")

    def test_v2_Y_9c_tank_shared_with_outside_is_not_a_gap(self):
        m = copy.deepcopy(CLEAN)
        m["tanks"].append({"id": "t_x", "name": "X tank", "holds": "claim", "shared_with": "o_merchant"})
        m["boxes"][0]["writes"].append("t_x")
        m["dictionary"].append({"name": "t_x", "is": "shared tank"})
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_v2_Y_1_no_dictionary_is_one_line(self):
        def f(m):
            m.pop("dictionary")
        self.planted(f, "[Y-1] the map has no dictionary: names are repeated per box and none is defined once")

    def test_v2_Y_1_element_name_not_in_dictionary(self):
        self.planted(lambda m: m["dictionary"].pop(0), "[Y-1]")

    def test_v2_Y_2_and_Y_7_unused_dictionary_entry_is_a_ghost(self):
        def f(m):
            m["dictionary"].append({"name": "spare part", "is": "a thing nobody names"})
        m = copy.deepcopy(CLEAN)
        f(m)
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 1, out)
        self.assertIn("[Y-2]", out)
        self.assertIn("[Y-7]", out)
        self.assertIn("spare part", out)

    def test_v2_Y_7_part_of_a_used_entry_is_not_a_ghost(self):
        m = copy.deepcopy(CLEAN)
        m["dictionary"].append({"name": "grade", "is": "the approver's grade", "part_of": "approval limit"})
        self.assertEqual(self.run_tool("check", m)[0], 0)

    def test_v2_Y_8_tank_holds_an_entity_that_does_not_exist(self):
        def f(m):
            m["tanks"][0]["holds"] = "no_such_entity"
        self.planted(f, "[Y-8]")

    def test_v2_Y_8_entity_with_no_tank(self):
        def f(m):
            m["tanks"] = []
            m["boxes"][0].pop("writes", None)
            m["boxes"][1].pop("reads", None)
        self.planted(f, "[Y-8]")

    def test_v2_Y_10_entity_attribute_not_in_dictionary(self):
        def f(m):
            m["entities"][0]["attributes"] = ["status"]
        self.planted(f, "[Y-10]")

    def test_v2_Y_9_name_differs_only_by_case(self):
        def f(m):
            m["boxes"][0]["elements"][1]["name"] = "Amount"
        self.planted(f, "[Y-9]")

    def test_v2_Y_9_name_differs_only_by_plural_s(self):
        def f(m):
            m["dictionary"].append({"name": "claims", "is": "a test duplicate"})
            m["boxes"][1]["elements"].append({"id": "1.2z", "name": "claims", "source": "carried", "from_box": "1.1"})
        self.planted(f, "[Y-9]")

    def test_v2_Y_12_attribute_set_and_never_read(self):
        def f(m):
            m["entities"][0]["attributes"] = ["status"]
            m["dictionary"].append({"name": "status", "is": "a test attribute"})
            m["boxes"][0]["elements"][0]["sets"] = "claim.status"
        self.planted(f, "[Y-12] entity 'claim' attribute 'status' is set and never read: the upload nobody checks")

    def test_v2_Y_12_attribute_never_set(self):
        def f(m):
            m["entities"][0]["attributes"] = ["status"]
            m["dictionary"].append({"name": "status", "is": "a test attribute"})
        self.planted(f, "[Y-12] entity 'claim' attribute 'status' is never set")

    def test_v2_Y_11_entity_never_created(self):
        def f(m):
            m["boxes"][0]["creates"] = ["other"]
            m["entities"].append({"id": "other", "name": "Other", "screen": "s_status", "homes": {h: S(f"{h} is said") for h in ("history", "issues", "documents", "compliance")}, "sees": S("sees is said")})
            m["tanks"].append({"id": "t_other", "name": "other", "holds": "other"})
            m["dictionary"].append({"name": "other", "is": "a test entity"})
        self.planted(f, "[Y-11] entity 'claim' is never created")

    def test_v2_Y_11_entity_never_ended(self):
        def f(m):
            m["boxes"][1]["ends"] = []
        self.planted(f, "[Y-11] entity 'claim' is never ended")

    def test_v2_Y_11_never_ends_with_reason_is_a_question_not_a_gap(self):
        m = copy.deepcopy(CLEAN)
        m["boxes"][0]["creates"] = ["claim"]
        m["entities"][0]["never_ends"] = {"held": "not needed", "reason": "a claim is kept forever for audit"}
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 0, out)
        self.assertIn("DRAFT [Y-11] entity 'claim' never ends: a claim is kept forever for audit", out)

    def test_v2_Y_14_state_never_reached(self):
        def f(m):
            m["entities"][0]["states"] = [{"code": 1010, "name": "raised"}, {"code": 1020, "name": "approved"}]
            m["entities"][0]["moves"] = []
        self.planted(f, "[Y-14] entity 'claim' state 1020 'approved' is reached by no move")

    def test_v2_Y_14_move_by_unknown_box_or_event(self):
        def f(m):
            m["entities"][0]["states"] = [{"code": 1010, "name": "raised"}, {"code": 1020, "name": "approved"}]
            m["entities"][0]["moves"] = [{"from": 1010, "to": 1020, "by": "9.9", "effect": "approved claim"}]
        self.planted(f, "[Y-14] entity 'claim' move 1010->1020 is by '9.9', which is no box and no event in the map")

    def test_v2_Y_15_effect_not_an_output_of_its_box(self):
        def f(m):
            m["entities"][0]["states"] = [{"code": 1010, "name": "raised"}, {"code": 1020, "name": "approved"}]
            m["entities"][0]["moves"] = [{"from": 1010, "to": 1020, "by": "1.2", "effect": "made up effect"}]
        self.planted(f, "[Y-15] entity 'claim' move 1010->1020 effect 'made up effect' is not an output of box '1.2'")

    def test_v2_Y_15_effect_by_event_not_a_response_box_output(self):
        def f(m):
            m["entities"][0]["states"] = [{"code": 1010, "name": "raised"}, {"code": 1020, "name": "approved"}]
            m["entities"][0]["moves"] = [{"from": 1010, "to": 1020, "by": "event:ev1", "effect": "made up effect"}]
        self.planted(f, "[Y-15] entity 'claim' move 1010->1020 effect 'made up effect' is not an output of event 'ev1''s response box(es)")

    def test_v2_Y_13_entity_with_states_and_no_moves(self):
        def f(m):
            m["entities"][0]["states"] = [{"code": 1010, "name": "raised"}, {"code": 1020, "name": "approved"}]
        self.planted(f, "[Y-13] entity 'claim' has states and no moves")

    def test_v2_Y_13_move_names_box_that_does_not_exist(self):
        def f(m):
            m["entities"][0]["states"] = [{"code": 1010, "name": "raised"}, {"code": 1020, "name": "approved"}]
            m["entities"][0]["moves"] = [{"from": 1010, "to": 1020, "by": "9.9", "effect": "x"}]
        self.planted(f, "[Y-13] entity 'claim' move names box '9.9', which is not in the map")

    def test_v2_Y_13_decision_box_two_labels_moves_no_state(self):
        def f(m):
            m["entities"][0]["states"] = [{"code": 1010, "name": "raised"}, {"code": 1020, "name": "approved"}]
            m["entities"][0]["moves"] = [{"from": 1010, "to": 1020, "by": "1.1", "effect": "claim"}]
        self.planted(f, "[Y-13] box '1.2' is kind 'decision' with more than one output label, and moves no entity's state")

    def test_v2_Y_13_decision_box_moves_no_state_with_reason_is_not_a_gap(self):
        m = copy.deepcopy(CLEAN)
        m["entities"][0]["states"] = [{"code": 1010, "name": "raised"}, {"code": 1020, "name": "approved"}]
        m["entities"][0]["moves"] = [{"from": 1010, "to": 1020, "by": "1.1", "effect": "claim"}]
        m["boxes"][1]["moves_no_state"] = "returning a claim is not a state of its own"
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 0, out)

    def test_v2_Y_13_no_entity_with_states_is_no_gap(self):
        rc, out = self.run_tool("check", CLEAN)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("[Y-13]", out)

    def test_v2_C_1_role_may_do_letter_no_box_does_it(self):
        def f(m):
            m["entities"][0]["roles"] = {"manager": "RUD"}
        self.planted(f, "[C-1] entity 'claim' role 'manager' may U it, and no box of that role does")

    def test_v2_C_1_box_does_letter_roles_does_not_allow(self):
        def f(m):
            m["entities"][0]["roles"] = {"manager": "RD"}
        self.planted(f, "[C-1] entity 'claim' role 'employee' does C to it, which 'roles' does not allow")

    def test_v2_C_1_entity_no_role_can_read(self):
        def f(m):
            m["boxes"][1]["reads"] = []
        self.planted(f, "[C-1] entity 'claim' can be read by no role")

    def test_v2_C_1_role_that_touches_no_entity_is_a_question_not_a_gap(self):
        m = copy.deepcopy(CLEAN)
        m["entities"][0]["roles"] = {"employee": "C", "manager": "RD", "clerk": ""}
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 0, out)
        self.assertIn("DRAFT [C-1] role 'clerk' touches no entity", out)

    def test_v2_C_1_no_entities_reports_nothing(self):
        def f(m):
            m.pop("entities")
            m["tanks"] = []
        m = copy.deepcopy(CLEAN)
        f(m)
        rc, out = self.run_tool("check", m)
        self.assertNotIn("[C-1]", out)

    def test_v2_C_1_grid_build(self):
        rc, out = self.run_tool("build", CLEAN)
        self.assertEqual(rc, 0, out)
        t = (self.spec / "walk" / "grid.md").read_text()
        self.assertIn("| role | claim |", t)
        self.assertIn("| Manager | RD |", t)
        self.assertIn("blank cell means the role has nothing to do with the thing", t)
        self.assertEqual(self.run_tool("build", None, "--check")[0], 0)

    def test_v2_Y_3_box_with_sheet_and_opens_is_a_gap(self):
        self.planted(lambda m: m["boxes"][0].__setitem__("opens", "1.1-detail"), "[Y-3] the box has a step sheet and is opened into smaller boxes")

    def test_v2_Y_3_box_opened_with_no_sheet_is_not_a_gap(self):
        m = copy.deepcopy(CLEAN)
        m["boxes"][0].pop("sheet")
        m["boxes"][0]["opens"] = "1.1-detail"
        rc, out = self.run_tool("check", m)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("[Y-3]", out)

    def test_v2_Y_4_top_level_sheet_names_box_not_in_map(self):
        def f(m):
            m["boxes"][0].pop("sheet")
            m["sheets"] = [{"box": "9.9", **SHEET}]
        self.planted(f, "[Y-4] step sheet names box '9.9', which is not in the map")

    def test_v2_Y_5_sheet_shows_nothing_of_an_element(self):
        def f(m):
            m["boxes"][0]["sheet"] = copy.deepcopy(SHEET)
            m["boxes"][0]["sheet"]["lines"]["shows"]["text"] = "nothing relevant here"
        self.planted(f, "[Y-5] the step sheet and the box do not match: shows nothing of 2 input(s): 'receipt photo', 'amount'")

    def test_v2_Y_5_does_next_makes_nothing_of_a_result(self):
        def f(m):
            m["boxes"][0]["sheet"] = copy.deepcopy(SHEET)
            m["boxes"][0]["sheet"]["lines"]["does"]["text"] = "nothing relevant here"
            m["boxes"][0]["sheet"]["lines"]["next"]["text"] = "nothing relevant here"
        self.planted(f, "[Y-5] the step sheet and the box do not match: next/does make nothing of 1 result(s): 'claim'")

    def test_v2_Y_5_lists_of_different_length_are_one_class(self):
        m = copy.deepcopy(CLEAN)
        m["boxes"][0]["sheet"]["lines"]["shows"]["text"] = "nothing"        # two inputs missing here
        m["boxes"][1]["sheet"]["lines"]["shows"]["text"] = "claim"          # two missing here, one shown
        m["boxes"][1]["elements"].append({"id": "1.2z", "name": "zone", "source": "master", "master": "md_limits"})
        ls = [l for l in self.classes(self.run_tool("check", m, "--classes-only")[1])[1] if l.split("  ")[1].startswith("Y-5") and "shows" in l]
        self.assertEqual(len(ls), 1, ls)

    def test_v2_Y_5_prose_that_names_a_key_word_shows_the_input(self):
        # a real product's sheets say "Shows Part A, the 58 items" for inputs named "TDD Part A responses": a key word is enough; a missing one still fails
        m = copy.deepcopy(CLEAN)
        m["boxes"][0]["sheet"]["lines"]["shows"]["text"] = "Shows the receipt the employee photographed."
        out = self.run_tool("check", m)[1]
        self.assertNotIn("'receipt photo'", out)
        self.assertIn("[Y-5] the step sheet and the box do not match: shows nothing of 1 input(s): 'amount'", out)

    def test_v2_Y_5_no_box_with_a_sheet_reports_nothing(self):
        m = copy.deepcopy(CLEAN)
        for b in m["boxes"]:
            b.pop("sheet", None)
            b["opens"] = "x-detail"
        rc, out = self.run_tool("check", m)
        self.assertNotIn("[Y-5]", out)

    def test_v2_Y_6_computed_from_name_no_box_has(self):
        self.planted(lambda m: m["boxes"][1]["elements"][2].__setitem__("from", ["per-diem rate"]), "[Y-6] it is computed from 'per-diem rate', which is no element of box 1.2, no tank or master data the box reads, and no dictionary part of one")


IDS = Path(__file__).resolve().parents[4] / "specs" / "product-walk-v2" / "check_ids.py"


@unittest.skipUnless(IDS.exists() and (IDS.parent / "spec.md").exists(), "check_ids.py and spec.md are not shipped with the skill")
class V2Declared(unittest.TestCase):
    """The table of checks (walkmap.CHECKS) and check_ids.py, which holds it to spec.md, the tests and the sources."""
    def ids(self, *args):
        r = subprocess.run([sys.executable, "-B", str(IDS), *args], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def edited(self, name, f):
        d = tempfile.mkdtemp()
        p = Path(d) / name
        p.write_text(f({"spec.md": IDS.parent / "spec.md", "walkmap.py": TOOL}[name].read_text()))
        return str(p)

    def test_v2_checks_table_declares_every_spec_id_with_a_source(self):
        rc, out = self.ids()
        self.assertEqual(rc, 0, out)
        self.assertIn("not built:", out)
        self.assertEqual(self.ids("--sources")[0], 0)

    def test_v2_check_ids_fails_on_a_spec_id_missing_from_the_table(self):
        rc, out = self.ids("--spec", self.edited("spec.md", lambda t: t + "\n| Y-99 | a rule | x |\n"))
        self.assertEqual(rc, 1, out)
        self.assertIn("Y-99", out)

    def test_v2_check_ids_fails_on_a_table_id_missing_from_the_spec(self):
        rc, out = self.ids("--spec", self.edited("spec.md", lambda t: t.replace("| Y-L |", "| Y-Lx |")))
        self.assertEqual(rc, 1, out)
        self.assertIn("Y-L", out)

    def test_v2_check_ids_fails_on_an_empty_source(self):
        wm = self.edited("walkmap.py", lambda t: t.replace('"Hollnagel, FRAM handbook 2018"', '""'))
        rc, out = self.ids("--sources", "--walkmap", wm)
        self.assertEqual(rc, 1, out)
        self.assertIn("F-1", out)

    def test_v2_check_ids_fails_on_a_built_check_with_no_test(self):
        wm = self.edited("walkmap.py", lambda t: re.sub(r'("Y-9a": \{[^\n]*)"built": True', r'\1"built": False', t) + '\nCHECKS["ZZ-1"] = {"source": "x", "rule": "x", "kind": "x", "built": True}\n')
        rc, out = self.ids("--walkmap", wm)
        self.assertEqual(rc, 1, out)
        self.assertIn("Y-L", out)


if __name__ == "__main__":
    unittest.main()
