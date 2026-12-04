#!/usr/bin/env python3
"""walkrun.py with two fake providers: the quote match, the second read by the other provider, resume, and the counts.
No model is called. Run: python3 skills/product-walk/tools/tests/test_walkrun.py"""
import copy, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE.parent / "walkrun.py"
sys.path.insert(0, str(HERE))
from test_walkmap import CLEAN  # noqa: E402

FAKE = '''
import json, os, re
LINES = ["who_where", "brought", "shows", "says", "does", "taps", "next", "revision", "wrong"]
WORDS = ["lean", "simple", "elegant", "efficient", "thoughtful"]
VIEW = {"act": ["trigger", "screen", "prefilled", "time_limit", "next"]}

def answer(prompt):
    brief = json.loads(prompt.split("THE BRIEF:\\n", 1)[1]) if "THE BRIEF:\\n" in prompt else {}
    if "Prove the reader wrong" in prompt:
        if os.environ.get("FAKE_CLEAN"):
            return json.dumps({"checked": 0, "refuted": [], "invented": [], "missed": ["one thing missed"], "missing_subjects": []})
        n = len(re.findall(r"(?m)^\\d+\\. ", prompt.split("Claims:", 1)[1].split("Use only the brief", 1)[0]))
        refuted = [{"n": 1, "quote": "approve or return the claim", "where": "1.2"}] if n >= 1 else []
        if n >= 2:
            refuted.append({"n": 2, "quote": "words that are nowhere in the brief", "where": "1.2"})
        subs = [{"subject": "programme", "quote": "programme is said"}, {"subject": "time", "quote": "words that are nowhere in the brief"}, {"subject": "the weather", "quote": "programme is said"}, {"subject": "dossier"}] if os.environ.get("FAKE_SUBJECTS") else []
        out = {"checked": n, "refuted": refuted, "invented": [], "missed": ["no word on partial approval"], "missing_subjects": subs}
        if os.environ.get("FAKE_NO_SUBJECTS"):
            out.pop("missing_subjects")
        return json.dumps(out)
    if brief.get("unit") == "stage":
        boxes = []
        for b in brief["boxes"]:
            lines = [{"line": l, "held": "yes", "quote": b["act"]} for l in LINES]
            answers = []
            if b["id"] == "1.2" and not os.environ.get("FAKE_CLEAN"):
                answers = [{"on": "1.2", "q": "why", "held": "no", "quote": "", "fix": "say what goes wrong without approval", "fix_on": "1.2"}]
                lines[8] = {"line": "wrong", "held": "no", "quote": "", "fix": "say what the screen shows with no signal", "fix_on": "1.2"}
                lines[2] = {"line": "shows", "held": "yes", "quote": "a quote the reader made up"}
            boxes.append({"id": b["id"], "answers": answers, "lines": lines, "words": [{"word": w, "pass": True, "line": ""} for w in WORDS]})
        if os.environ.get("FAKE_LEAVE_OUT"):
            boxes = boxes[:-1]
        extra = [{"what": "the second sign-off", "where": "1.2", "why_cut": "nobody reads it"}] if os.environ.get("FAKE_CUT") else []
        return json.dumps({"boxes": boxes, "extra": extra, "overrides": []})
    name = brief["person"]["name"]
    return json.dumps({"who_and_when": "at work", "unserved": [], "unasked": [], "breaks": [], "overrides": [],
                       "needs": [{"need_no": 0, "row": "r", "need": "do my part", "view": "act", "checks": [{"check": c, "held": "yes", "quote": name} for c in VIEW["act"]]}]})

def second_provider(prompt):
    return answer(prompt)

def claude(prompt):
    if os.environ.get("FAKE_CLAUDE_DOWN"):
        raise RuntimeError("quota: out of room")
    return answer(prompt)
'''


class WalkRun(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.spec = Path(self.tmp.name) / "specs" / "901-expenses"
        (self.spec / "walk").mkdir(parents=True)
        m = copy.deepcopy(CLEAN)
        m["people"][0].update(confirmed_by="a named holder", date="2026-11-20")
        m["people"][1].update(confirmed_by="a named holder", date="2026-11-20")
        m["people"][2]["waived"] = "the owner stands in for the clerk this month"
        self.map = m
        (self.spec / "walk" / "map.json").write_text(json.dumps(m))
        self.fake = Path(self.tmp.name) / "fake.py"
        self.fake.write_text(FAKE)

    def tearDown(self):
        self.tmp.cleanup()

    def tool(self, *args, **env):
        r = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, env={**os.environ, "WALK_FAKE": str(self.fake), **env})
        return r.returncode, r.stdout + r.stderr

    def result(self, name, rnd="round-1"):
        return json.loads((self.spec / "walk" / rnd / (name + ".json")).read_text())

    def test_briefs_hold_the_map_and_go_stale(self):
        rc, out = self.tool("briefs", str(self.spec))
        self.assertEqual(rc, 0, out)
        names = sorted(p.name for p in (self.spec / "walk" / "briefs").glob("*.json"))
        self.assertEqual(names, ["person-clerk.json", "person-employee.json", "person-manager.json", "stage-1.json"])
        b = json.loads((self.spec / "walk" / "briefs" / "person-manager.json").read_text())
        self.assertEqual([r["kind"] for r in b["flow"]], ["act"])
        self.assertEqual(self.tool("briefs", str(self.spec), "--check")[0], 0)
        self.map["boxes"][0]["act"] = "raise a claim"
        (self.spec / "walk" / "map.json").write_text(json.dumps(self.map))
        self.assertEqual(self.tool("briefs", str(self.spec), "--check")[0], 1)
        rc, out = self.tool("run", str(self.spec), "round-1")
        self.assertEqual(rc, 1)
        self.assertIn("older than the map", out)

    def test_the_attack_prompt_names_the_eleven_subjects_with_or_without_claims(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("walkrun", TOOL)
        wr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wr)
        for claims in ([], ["NO: something"]):
            t = wr.attack_task("head", claims)
            for k in ("programme", "readers", "measures", "feeders", "dossier", "time", "evidence", "rules", "exits", "handoffs", "checklists", "worst that can happen", '"heavy"', '"missing_subjects"'):
                self.assertIn(k, t)
        self.assertEqual(len(wr.ALL_SUBJECTS), 11)

    def test_briefs_carry_the_subjects_entities_and_measures(self):
        self.tool("briefs", str(self.spec))
        b = json.loads((self.spec / "walk" / "briefs" / "stage-1.json").read_text())
        self.assertIn("programme", b["product_questions"])
        self.assertEqual(b["entities"][0]["id"], "claim")
        self.assertIn("time", b["stage"])
        self.assertIn("measure", b["boxes"][1]["tracks"][0])
        self.assertIn("life", b["master_data"][0])

    def test_a_round_end_to_end(self):
        self.tool("briefs", str(self.spec))
        rc, out = self.tool("run", str(self.spec), "round-1", "--jobs", "2")
        self.assertEqual(rc, 0, out)
        d = self.result("stage-1")
        self.assertEqual((d["walker"], d["attacker"]), ("second_provider", "claude"))
        kinds = [(c["kind"], c.get("line") or c.get("q")) for c in d["claims"]]
        self.assertEqual(kinds, [("answer", "why"), ("line", "shows"), ("line", "wrong")])        # the made-up "yes" quote became a claim
        self.assertTrue(d["claims"][1]["unquoted_yes"])
        self.assertIn("refuted", d["claims"][0])                                                   # refuted with a quote that is in the brief
        self.assertNotIn("refuted", d["claims"][1])                                                # a refutation whose quote is not in the brief does not count
        self.assertEqual(d["refutations_with_no_quote_in_brief"], 1)
        self.assertEqual(d["shape_faults"], [])
        self.assertIn("kept", self.tool("run", str(self.spec), "round-1")[1])                      # a finished brief is not walked again
        rc, out = self.tool("collect", str(self.spec), "round-1")
        self.assertEqual(rc, 0, out)
        c = json.loads((self.spec / "walk" / "counts.json").read_text())
        r = c["rounds"][0]
        self.assertEqual((r["walker"], r["attacker"], r["W2"], r["W1"], r["W8"], r["new_claims_stood"]), ("second_provider", "claude", 2, 0, 4, 2))   # every brief got a second read, so four missed lists
        self.assertEqual(r["reads"], [{"walker": "second_provider", "attacker": "claude", "briefs": 4}])
        self.assertEqual(r["size"], {"boxes": 3, "elements": 5, "screens": 4})
        self.assertEqual(c["outcome"]["target"], 4)
        self.assertEqual([x.get("waived") is not None for x in c["roles"]], [False, False, True])

    def test_gap13_a_missing_subject_counts_once_a_round_in_W8(self):
        self.tool("briefs", str(self.spec))
        self.tool("run", str(self.spec), "round-1", "--jobs", "2", FAKE_SUBJECTS="1")
        d = self.result("stage-1")
        self.assertEqual(d["missing_subjects"], [{"subject": "programme", "quote": "programme is said"}])   # no quote in the brief, no such subject, no quote at all: all dropped
        self.assertEqual(d["subjects_with_no_quote_in_brief"], 3)
        self.tool("collect", str(self.spec), "round-1")
        self.assertEqual(json.loads((self.spec / "walk" / "counts.json").read_text())["rounds"][0]["W8"], 4 + 1)   # four briefs name it, it counts once

    def test_gap13_an_attack_that_leaves_the_subjects_out_is_not_a_second_read(self):
        self.tool("briefs", str(self.spec))
        self.tool("run", str(self.spec), "round-1", "--jobs", "2", FAKE_NO_SUBJECTS="1")
        self.assertFalse(self.result("stage-1")["attack_ran"])                                      # a left-out answer is never read as "none missing"
        self.assertNotEqual(self.tool("collect", str(self.spec), "round-1")[0], 0)

    def test_the_runners_counts_pass_the_real_check(self):
        """Two dry rounds from the runner, collected, then read by walk-check.py: the two tools agree on the file."""
        check = os.environ.get("WALK_CHECK") or str(Path(__file__).resolve().parents[1] / "walk-check.py")
        if not Path(check).is_file():
            self.skipTest("walk-check.py is not installed; set WALK_CHECK to its path")
        (self.spec / "prd.md").write_text("the PRD as it was walked")
        for b in self.map["boxes"]:                                  # every answer comes from a ruling, so none lacks a PRD line (W6)
            for h in [b] + b.get("elements", []) + b.get("tracks", []):
                for a in (h.get("answers") or {}).values():
                    a["src"] = "ruling:R-1"
        (self.spec / "walk" / "map.json").write_text(json.dumps(self.map))
        self.tool("briefs", str(self.spec))
        for rnd in ("round-1", "round-2"):
            rc, out = self.tool("run", str(self.spec), rnd, FAKE_CLEAN="1")
            self.assertEqual(rc, 0, out)
            rc, out = self.tool("collect", str(self.spec), rnd)
            self.assertEqual(rc, 0, out)
        c = json.loads((self.spec / "walk" / "counts.json").read_text())
        self.assertEqual([(r["walker"], r["attacker"], r["new_claims_stood"]) for r in c["rounds"]], [("second_provider", "claude", 0)] * 2)
        run = lambda: subprocess.run([sys.executable, check, str(self.spec)], capture_output=True, text=True, env={**os.environ, "WALK_CUTOFF": "2000-01-01"})
        r = run()
        self.assertEqual(r.returncode, 1, r.stdout)                  # honest: the fake attacker listed things missed, and nothing was cut
        self.assertIn("W8=", r.stdout)
        self.assertNotIn("no second read", r.stdout)
        self.assertNotIn("one provider", r.stdout)
        for rr in c["rounds"]:
            rr["W8"] = 0
        c["no_cuts_reason"] = "a two-box map; each box was questioned and kept"
        (self.spec / "walk" / "counts.json").write_text(json.dumps(c))
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout)
        (self.spec / "prd.md").write_text("the PRD, changed after the walk")
        self.assertEqual(run().returncode, 1)

    def test_a_drafted_outside_party_counts_in_w5(self):
        self.map["outside"][0]["ruled_by"] = "draft:x"
        (self.spec / "walk" / "map.json").write_text(json.dumps(self.map))
        self.tool("briefs", str(self.spec))
        self.tool("run", str(self.spec), "round-1", FAKE_CLEAN="1")
        rc, out = self.tool("collect", str(self.spec), "round-1")
        self.assertEqual(rc, 0, out)
        c = json.loads((self.spec / "walk" / "counts.json").read_text())
        self.assertEqual(c["rounds"][0]["W5"], 1)

    def test_a_ruling_covers_only_the_cut_it_names(self):
        w4 = lambda: json.loads((self.spec / "walk" / "counts.json").read_text())["rounds"][0]["W4"]
        for ruled, want in (([{"what": "some other cut"}, {"what": "a third cut"}], 1), ([{"what": "The second  sign-off"}], 0)):
            self.map["cuts_ruled"] = ruled
            (self.spec / "walk" / "map.json").write_text(json.dumps(self.map))
            self.tool("briefs", str(self.spec))
            self.tool("run", str(self.spec), "round-1", FAKE_CLEAN="1", FAKE_CUT="1")
            rc, out = self.tool("collect", str(self.spec), "round-1")
            self.assertEqual(rc, 0, out)
            self.assertEqual(w4(), want, ruled)

    def test_both_orders_in_one_round(self):
        self.map["boxes"][1]["act"] = "approve or return the claim " + "x" * 91000    # this brief goes to Claude to walk; the rest to the second provider
        (self.spec / "walk" / "map.json").write_text(json.dumps(self.map))
        self.tool("briefs", str(self.spec))
        self.tool("run", str(self.spec), "round-1")
        rc, out = self.tool("collect", str(self.spec), "round-1")
        self.assertEqual(rc, 0, out)
        r = json.loads((self.spec / "walk" / "counts.json").read_text())["rounds"][0]
        self.assertEqual((r["walker"], r["attacker"]), ("second_provider", "claude"))
        self.assertIn({"walker": "claude", "attacker": "second_provider", "briefs": 2}, r["reads"])      # the stage part and the manager's own brief both hold the long box

    def test_no_second_provider_means_the_round_does_not_count(self):
        self.tool("briefs", str(self.spec))
        self.tool("run", str(self.spec), "round-1", FAKE_CLAUDE_DOWN="1")
        d = self.result("stage-1")
        self.assertFalse(d["attack_ran"])
        self.assertIsNone(d["attacker"])
        rc, out = self.tool("collect", str(self.spec), "round-1")
        self.assertEqual(rc, 1)
        self.assertIn("briefs with no second read", out)
        self.assertFalse((self.spec / "walk" / "counts.json").exists())

    def test_a_box_left_out_is_walked_again_and_never_counted(self):
        self.tool("briefs", str(self.spec))
        self.tool("run", str(self.spec), "round-1", FAKE_LEAVE_OUT="1")
        self.assertEqual(self.result("stage-1")["shape_faults"], ["box 1.2 not walked"])
        rc, out = self.tool("collect", str(self.spec), "round-1")
        self.assertEqual(rc, 1)
        self.assertIn("left out", out)
        self.tool("run", str(self.spec), "round-1")                                               # the same command walks it again
        self.assertEqual(self.result("stage-1")["shape_faults"], [])

    def test_a_long_brief_goes_to_claude_and_second_provider_attacks_in_parts(self):
        self.map["boxes"][1]["act"] = "approve or return the claim " + "x" * 91000    # the box the fake reader finds gaps in
        (self.spec / "walk" / "map.json").write_text(json.dumps(self.map))
        self.tool("briefs", str(self.spec))
        rc, out = self.tool("run", str(self.spec), "round-1", "--only", "stage-1")
        self.assertEqual(rc, 2)                                                                    # the stage was cut into parts, so that name is gone
        self.assertIn("no such brief", out)
        self.tool("run", str(self.spec), "round-1", "--only", "stage-1-2of2")
        d = self.result("stage-1-2of2")
        self.assertEqual((d["walker"], d["attacker"]), ("claude", "second_provider"))
        self.assertGreater(d["attack_parts"], 1)
        self.assertEqual(d["missing_subjects"], [])                                                 # like the missed list, not taken from a read in parts

    def test_a_result_from_a_changed_brief_is_not_counted(self):
        self.tool("briefs", str(self.spec))
        self.tool("run", str(self.spec), "round-1")
        self.map["boxes"][0]["act"] = "raise a claim"
        (self.spec / "walk" / "map.json").write_text(json.dumps(self.map))
        self.tool("briefs", str(self.spec))
        rc, out = self.tool("collect", str(self.spec), "round-1")
        self.assertEqual(rc, 1)
        self.assertIn("has since changed", out)


if __name__ == "__main__":
    unittest.main()
