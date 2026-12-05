#!/usr/bin/env python3
"""walkrun — one round of the walk on a map of any size, with no session in the loop.

    walkrun.py briefs  <spec folder>            cut walk/map.json into briefs under walk/briefs/ (--check: exit 1 if stale)
    walkrun.py run     <spec folder> <round>    walk every brief and have the other provider attack every claim
                                                [--only <brief> ...] [--jobs N] [--claude-walks]
    walkrun.py collect <spec folder> <round>    check the round, print its counts, and add the round to walk/counts.json

A brief is one life stage (forward walk) or one person (backward walk), whole, with the product's principles and house
rules on top. A reader gets the brief inside its prompt and nothing else: workers run with tools off.
One provider walks and a different one attacks, or the other way round. One provider never makes both reads of a brief.
A prompt for the second provider is never over 90,000 characters: its CLI may cut a longer one and say nothing. A brief that does not
fit goes to Claude to walk, and the second provider attacks it in parts.
Every quote is matched against the brief by code. A "yes" whose quote is not in the brief becomes a "no". A refutation
whose quote is not in the brief does not refute.
A brief already walked and attacked across providers is skipped, so a stopped run carries on where it stopped.

What code can count, code counts (tools/walkmap.py): gaps in the map, drafts not ruled, answers with no PRD line.
What needs reading, the readers judge: whether each answer really answers its question, the nine lines, the five words.
Exit: 0 ok · 1 the round is not fit to count, or a brief failed · 2 usage.
"""
import concurrent.futures as cf, hashlib, importlib.util, json, os, re, shlex, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
_wm = importlib.util.spec_from_file_location("walkmap", HERE / "walkmap.py")
walkmap = importlib.util.module_from_spec(_wm)
_wm.loader.exec_module(walkmap)

SECOND_PROVIDER_LIMIT = 90000
LIMIT = 60000          # a brief's own size; with the task and the principles the prompt stays under SECOND_PROVIDER_LIMIT
VIEW = {"act": ["trigger", "screen", "prefilled", "time_limit", "next"], "verify": ["proof", "claimant", "recourse"],
        "report": ["view", "period_and_date", "drill_down", "audience"]}
SEVEN, LINES, WORDS = walkmap.SEVEN, walkmap.LINES, walkmap.WORDS
ALL_SUBJECTS = list(walkmap.SUBJECTS) + ["handoffs (the hand-offs inside a stage)", "checklists (a checklist per person)"]   # the eleven subjects


# ------------------------------------------------------------------ the two providers

def second_provider(prompt):
    """The second reader: any command that takes the prompt on stdin and prints one answer on stdout.
    Optional: set WALK_SECOND_PROVIDER_CMD (e.g. "my-llm-cli --no-tools"). Unset, only Claude can read, and a run needs the command or --claude-walks to be of use."""
    if len(prompt) > SECOND_PROVIDER_LIMIT:
        raise RuntimeError(f"configuration: prompt of {len(prompt)} characters is over the {SECOND_PROVIDER_LIMIT} the second provider's CLI passes whole")
    cmd = os.environ.get("WALK_SECOND_PROVIDER_CMD")
    if not cmd:
        raise RuntimeError("configuration: set WALK_SECOND_PROVIDER_CMD to a command that reads the prompt on stdin and prints the answer")
    r = subprocess.run(shlex.split(cmd), input="Answer in one message. Do not call any tool: everything you need is in this prompt.\n\n" + prompt,
                       capture_output=True, text=True, timeout=900)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout)[-300:])
    return r.stdout


def claude(prompt):
    """Claude with the prompt on stdin, tools off, in an empty folder so it reads nothing but the prompt."""
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(["claude", "-p", "--model", os.environ.get("WALK_CLAUDE_MODEL", "sonnet"), "--safe-mode", "--disable-slash-commands", "--no-chrome",
                            "--no-session-persistence", "--tools", "", "--output-format", "json"], input=prompt, capture_output=True, text=True, timeout=900, cwd=d)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout)[-300:])
    return json.loads(r.stdout)["result"]


def providers():
    fake = os.environ.get("WALK_FAKE")                  # tests only: a python file that defines second_provider(prompt) and claude(prompt)
    if fake:
        spec = importlib.util.spec_from_file_location("walk_fake", fake)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return {"second_provider": mod.second_provider, "claude": mod.claude}
    return {"second_provider": second_provider, "claude": claude}


# ------------------------------------------------------------------ briefs

def fold(s):
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def top(d):
    return {"product": d.get("product"), "outcome": d.get("outcome"), "principles": d.get("principles", []), "house_rules": d.get("house_rules", []),
            "must_not": d.get("must_not", []), "product_questions": d.get("product_questions", {}), "entities": d.get("entities", [])}


def briefs(m):
    d, out = m.d, {}
    for s in m.stages:
        bs = [b for b in m.in_order() if b.get("stage") == s["id"]]
        used = {x for b in bs for x in [b.get("screen")] + [e.get("screen") for e in b.get("elements", [])] + [t.get("view") for t in b.get("tracks", [])] if x}
        md = {e.get("master") for b in bs for e in b.get("elements", []) if e.get("source") == "master"} | {r for b in bs for e in b.get("elements", []) for r in e.get("from", []) if r in m.master}
        parts, cur = [], []
        for b in bs:                                     # a stage too long for one read is cut by whole boxes
            if cur and len(json.dumps(cur + [b], ensure_ascii=False)) > LIMIT:
                parts.append(cur); cur = []
            cur.append(b)
        parts.append(cur)
        for n, part in enumerate(parts, 1):
            b = {"unit": "stage", **top(d), "stage": s, "boxes": part, "screens": [m.screens[x] for x in sorted(used) if x in m.screens],
                 "master_data": [m.master[x] for x in sorted(md) if x in m.master]}
            if len(parts) > 1:
                b["part"] = f"{n} of {len(parts)}. This brief holds these boxes whole. The stage's other boxes are judged in other briefs: " + ", ".join(x["id"] for k, p in enumerate(parts, 1) if k != n for x in p)
            out[f"stage-{re.sub(r'[^A-Za-z0-9]+', '-', str(s['id']))}" + (f"-{n}of{len(parts)}" if len(parts) > 1 else "") + ".json"] = b
    for pid, p in m.people.items():
        rows = [{"kind": k, "box": (b or {}).get("id"), "row": x} for k, b, x in m.rows(pid)]
        mine = {r["box"] for r in rows if r["box"]}
        out[f"person-{re.sub(r'[^A-Za-z0-9]+', '-', str(pid))}.json"] = {
            "unit": "person", **top(d), "person": p, "flow": rows,
            "boxes_they_are_in": [{k: b.get(k) for k in ("id", "stage", "person", "act", "screen", "answers", "out", "sheet", "keeps")} for b in m.in_order() if b["id"] in mine],
            "screens": [s for s in m.screens.values() if any(s["id"] in (r["row"].get("screen"), r["row"].get("view")) for r in rows)]}
    return {k: json.dumps(v, ensure_ascii=False, indent=1) + "\n" for k, v in out.items()}


# ------------------------------------------------------------------ the prompts (references/walk.md sections 3 to 6)

RULES = """Rules for your answer:
- Use only the brief below. A thing the brief does not hold is a "no". Do not fill it from general knowledge of such tools.
- "held" is "yes" only when you can quote the brief. Put the quote, cut to under 25 words and copied exactly, in "quote". "not needed" needs the reason in "quote".
- The brief opens with "principles" and "house_rules". A check that a house rule settles is held: quote the rule's id and words. Do not ask for it again per screen.
- An answer that is there but does not answer its question is a "no". "As needed", "the usual way" and "to be decided" answer nothing.
- Quote names exactly as the brief writes them: box ids, element ids, screen names.
- For every "no", write "fix": the exact words to add to the map, as short as the need allows, and "fix_on": the box id, element id or screen it belongs on. A fix must follow from the principles or from text in the brief. If it needs a number, a named person or a policy that neither gives, do not make one up: set "owner_only" true and write one "question" with your "recommendation".
- Be strict both ways: what is needed and absent, and what is present that nobody needs.
- If text marked as the owner's ruling breaks a principle, do not follow it silently: report it under "overrides".
- Skip no box, no element and no check. Plain words. Short sentences. No praise.
- Answer with one JSON object and nothing else. No code fence, no text before or after."""


def stage_task(head):
    return f"""{head}

You are checking one life stage, walking it forwards box by box. The brief at the end holds the stage, its boxes in order, their screens and the master data they read. A box is one person making one decision or taking one action, or one thing the tool does alone. Each box has its own seven "answers" (why, who, what, when, where, how, how_much), its "elements" (each with how it gets into the box, who brings it, the screen it is brought on, and its own seven answers), the things "tracks" people watch in it, what comes "out", and a step "sheet" for its screen.

For every box, in order, and skipping none:
1. "answers": for each of the seven answers of the box, and of each element a person brings, and of each thing tracked, say whether the answer really answers its question. Give one entry per answer you judge "no". Do not list the ones that hold.
   why = why the step or element is needed. who = the one person. what = the thing itself. when = what tells them and by when. where = the screen. how = what is prefilled, what they do, the proof. how_much = the amount of the thing, the number reported about it, or how often.
2. "lines": the nine lines of the box's step sheet. For each line write "held" and, when it is "no", the fix.
   who_where: the person, phone on site or desk. brought: the task, message or date that opened the screen. shows: every element of the box, each with who brought it, when and its proof. says: the one line at the top, the name of each act, and the reason shown when an act is not open; "yes" only if the brief gives the top line and the blocked reasons. does: the one main act and each field, with why the tool could not know it. taps: the number of taps to the finished main act. next: who gets it, what message, which clock starts. revision: what happens when the work comes back. wrong: nothing to show, loading, failed, no signal.
   A box the tool does alone has no screen: its lines are "not needed".
3. "words": five entries, one per word, each "pass" true or false, with the "line" that fails it.
   lean: everything the person needs is here, and nothing that no one needs. simple: one question, one main act. elegant: it works the way the same kind of thing works elsewhere in the brief. efficient: no wasted tap, field, screen or wait. thoughtful: the tool did its part first, says why an act is blocked and who holds it, and says what happens next.
Last, "extra": any box, element, tracked thing, screen or master data in the brief that nothing needs, or that repeats another. Say why it could be cut.

{RULES}

Shape of the answer:
{{"boxes": [{{"id": "...", "answers": [{{"on": "box id or element id", "q": "why", "held": "no", "quote": "...", "fix": "...", "fix_on": "...", "owner_only": false, "question": "...", "recommendation": "..."}}], "lines": [{{"line": "who_where", "held": "yes|no|not needed", "quote": "...", "fix": "...", "fix_on": "...", "owner_only": false, "question": "...", "recommendation": "..."}}], "words": [{{"word": "lean", "pass": true, "line": "", "fix": "..."}}]}}], "extra": [{{"what": "...", "where": "...", "why_cut": "..."}}], "overrides": [{{"ruling": "...", "principle": "...", "what_changes": "..."}}]}}"""


def person_task(head):
    return f"""{head}

You are checking one person, working backwards from them. The brief at the end holds the person, where they work, their "needs" in their words if any are listed, and their "flow": every row of the map that names them, in the order of work. A row is something they supply, a decision or action they take, or something they track. The brief also holds the boxes they are in.

Do this:
1. who_and_when: where the person is when they open the tool, and what just happened.
2. List every need of this person. Start from each listed need, in order, and give "need_no" as its position (1 for the first). Then one need for each row of their flow that no listed need covers; give such a need "need_no": 0 and "row" as the row's id.
3. Put each need in one view. If it spans two, list it once per view.
   - act (what waits on me, and where do I do it): checks are trigger, screen, prefilled, time_limit, next.
   - verify (is what I was told true, and is the work right): checks are proof, claimant, recourse.
   - report (where does my work stand, what do I tell people above and beside me): checks are view, period_and_date, drill_down, audience.
4. For each need give one entry in "checks" for every check of its view, no more and no fewer.
5. "unserved": every listed need that no row of their flow serves. "unasked": every row of their flow that serves no need anyone would have.
6. "breaks": every point where they must act and nothing in their flow tells them it has arrived, and every point where they supply something and never see what became of it.

{RULES}

Shape of the answer:
{{"who_and_when": "...", "needs": [{{"need_no": 1, "row": "", "need": "...", "view": "act|verify|report", "checks": [{{"check": "trigger", "held": "yes|no|not needed", "quote": "...", "fix": "...", "fix_on": "...", "owner_only": false, "question": "...", "recommendation": "..."}}]}}], "unserved": ["..."], "unasked": [{{"what": "...", "where": "...", "why_cut": "..."}}], "breaks": ["..."], "overrides": [{{"ruling": "...", "principle": "...", "what_changes": "..."}}]}}"""


def attack_task(head, claims):
    return f"""{head}

A first reader checked the brief at the end and made the numbered claims below. Prove the reader wrong wherever the brief allows it.
If there are no claims, the first reader found nothing: leave "refuted" and "invented" empty and answer "missed" and "heavy" only.

For each claim:
- A "NO" claim says the brief does not hold something, or that an answer does not answer its question. It is refuted when you can quote brief text that holds it. Give the claim's number as "n", the exact quote, and where it sits (box id, element id or screen name).
- A "FAIL" claim says a box fails one word of the test. It is refuted when the brief's text shows it does not.
- A "CUT" claim says something is unused. It is refuted when a box, an element or a row in the brief uses it.
- If you cannot quote such text, the claim stands; do not list it. First readers make false gaps in about one claim in four, so search before letting a claim stand.
Separately, list under "invented" every claim whose proposed fix makes up a number, a named person or a policy that neither the brief nor its principles give.
Under "missed", list up to five things clearly absent or clearly wasteful in the brief that no claim covers. One line each.
In every round, also answer "missing_subjects" (not under "missed"). Eleven subjects must be thought through in every product: {", ".join(ALL_SUBJECTS)}. The last two are made by code and need no answer in the brief: never list them. List one of the first nine only when the brief's own answer for it does not answer it: give the subject's key as "subject" and the exact words of that answer as "quote". A subject with no quote is not listed. An empty list is a good answer.
Size each fix by the worst that can happen without it: money lost, a record lost, work stuck, or nothing much. Under "heavy", list every fix, in a claim or in the brief, that is heavier than its worst case: say the fix and its worst case.

Claims:
{chr(10).join(f"{i}. {c}" for i, c in enumerate(claims, 1)) or "(none: the first reader found nothing)"}

Use only the brief. Copy quotes exactly. Plain words. Answer with one JSON object and nothing else:
{{"checked": 0, "refuted": [{{"n": 1, "quote": "...", "where": "..."}}], "invented": [{{"n": 2, "why": "..."}}], "missed": ["..."], "missing_subjects": [{{"subject": "programme", "quote": "..."}}], "heavy": [{{"fix": "...", "worst": "money lost|a record lost|work stuck|nothing much"}}]}}"""


# ------------------------------------------------------------------ claims, and the quote match

def claims_of(name, r, brief_text):
    """Every "no", failed word and proposed cut as a numbered claim. A "yes" whose quote is not in the brief becomes a "no"."""
    out, text = [], fold(brief_text)

    def unquoted(x):
        return x.get("held") == "yes" and (not x.get("quote") or fold(x["quote"]) not in text)

    if name.startswith("stage-"):
        for b in r.get("boxes", []):
            for x in b.get("answers", []):
                if x.get("held") == "no":
                    out.append({"kind": "answer", "box": b["id"], "on": x.get("on"), "q": x.get("q"), **{k: x.get(k) for k in ("fix", "fix_on", "owner_only", "question", "recommendation")}})
            for x in b.get("lines", []):
                if x.get("held") == "no" or unquoted(x):
                    out.append({"kind": "line", "box": b["id"], "line": x.get("line"), "unquoted_yes": unquoted(x), **{k: x.get(k) for k in ("fix", "fix_on", "owner_only", "question", "recommendation")}})
            for x in b.get("words", []):
                if x.get("pass") is False:
                    out.append({"kind": "word", "box": b["id"], "word": x.get("word"), "text": x.get("line"), "fix": x.get("fix")})
        out += [{"kind": "cut", "text": x.get("what"), "where": x.get("where"), "why": x.get("why_cut")} for x in r.get("extra", [])]
    else:
        for i, n in enumerate(r.get("needs", [])):
            for x in n.get("checks", []):
                if x.get("held") == "no" or unquoted(x):
                    out.append({"kind": "need", "view": n.get("view"), "check": x.get("check"), "need": n.get("need"), "unquoted_yes": unquoted(x), **{k: x.get(k) for k in ("fix", "fix_on", "owner_only", "question", "recommendation")}})
        out += [{"kind": "unserved", "text": x} for x in r.get("unserved", [])] + [{"kind": "break", "text": x} for x in r.get("breaks", [])]
        out += [{"kind": "cut", "text": x.get("what"), "where": x.get("where"), "why": x.get("why_cut")} for x in r.get("unasked", [])]
    for k, c in enumerate(out, 1):
        c["n"] = k
    return out


def say(c):
    fix = c.get("fix") or ("owner question: " + c["question"] if c.get("question") else "none")
    k = c["kind"]
    if k == "answer":
        return f'NO: the answer to "{c.get("q")}" on {c.get("on")} (box {c["box"]}) does not answer its question. Proposed fix: {fix}'
    if k == "line":
        return f'NO (line {c["line"]}) at box {c["box"]}' + (", the reader's quote is not in the brief" if c.get("unquoted_yes") else "") + f'. Proposed fix: {fix}'
    if k == "word":
        return f'FAIL ({c["word"]}) at box {c["box"]}: {c.get("text")}. Proposed fix: {fix}'
    if k == "need":
        return f'NO ({c["view"]}: {c["check"]}) for the need "{c.get("need")}". Proposed fix on {c.get("fix_on") or "?"}: {fix}'
    if k == "cut":
        return f'CUT: {c.get("text")} @ {c.get("where")}. Reason to cut: {c.get("why")}'
    return f'NO ({k}): {c.get("text")}'


def shape(name, r, brief):
    """What the reader was told to return and did not. A check or a box left out is not answered; it is never read as held."""
    bad = []
    if name.startswith("stage-"):
        got = {b.get("id"): b for b in r.get("boxes", [])}
        for b in brief["boxes"]:
            x = got.get(b["id"])
            if x is None:
                bad.append(f"box {b['id']} not walked"); continue
            have = [l.get("line") for l in x.get("lines", [])]
            bad += [f"box {b['id']} lacks line {l}" for l in LINES if l not in have]
            if len(x.get("words", [])) < 5:
                bad.append(f"box {b['id']} has {len(x.get('words', []))} of 5 words")
    else:
        for n in r.get("needs", []):
            have = [c.get("check") for c in n.get("checks", [])]
            bad += [f"need '{str(n.get('need'))[:40]}' ({n.get('view')}) lacks check {c}" for c in VIEW.get(n.get("view"), ["a known view"]) if c not in have]
        listed = (brief.get("person") or {}).get("needs") or []
        seen = {n.get("need_no") for n in r.get("needs", [])}
        bad += [f"need {i} not walked: {str(w)[:50]}" for i, w in enumerate(listed, 1) if i not in seen]
        if not r.get("needs") and brief.get("flow"):
            bad.append("no need listed although the person has a flow")
    return bad


def ask(chain, prompt, need):
    errs = []
    for name, call in chain:
        for _ in (1, 2):
            try:
                obj = json.loads(re.search(r"\{.*\}", call(prompt), re.S).group(0))
                if all(k in obj for k in need):
                    return name, obj, errs
                errs.append(f"{name}: answer lacks {[k for k in need if k not in obj]}")
            except Exception as e:                       # out of quota, a timeout, or prose in place of JSON
                errs.append(f"{name}: {type(e).__name__}: {str(e)[:160]}")
                if "quota" in str(e).lower() or "configuration" in str(e).lower():
                    break
    return None, None, errs


def split(brief_text, room):
    """A long brief as several whole briefs under `room` characters: each list is dealt out item by item, the rest repeated."""
    d = json.loads(brief_text)
    fixed = {k: v for k, v in d.items() if not isinstance(v, list)}
    out, cur, size = [], {}, 0
    for k, v in d.items():
        for x in v if isinstance(v, list) else []:
            n = len(json.dumps(x, ensure_ascii=False, indent=1)) + 8
            if cur and size + n > room:
                out.append(cur); cur, size = {}, 0
            cur.setdefault(k, []).append(x); size += n
    return [json.dumps({**fixed, **c}, ensure_ascii=False, indent=1) for c in out + [cur]]


def attack(P, head, walker, cl, brief_text):
    """The second read, by the provider that did not walk. Returns (provider, verdict, errors, parts).
    A refutation is a quote from the brief, so a long brief is attacked part by part: a claim is refuted if any part holds
    the quote; a fix is invented only if every part says so; the missed list is not taken from a read in parts."""
    chain = [(n, P[n]) for n in ("claude", "second_provider") if n != walker]
    task, need = attack_task(head, [say(c) for c in cl]), ["refuted", "invented", "missed", "missing_subjects"]
    if chain[0][0] != "second_provider" or len(task) + len(brief_text) + 300 <= SECOND_PROVIDER_LIMIT:
        return (*ask(chain, task + "\n\nTHE BRIEF:\n" + brief_text, need), 1)
    fixed = len(json.dumps({k: v for k, v in json.loads(brief_text).items() if not isinstance(v, list)}, ensure_ascii=False, indent=1))
    ps = split(brief_text, SECOND_PROVIDER_LIMIT - len(task) - fixed - 5000)
    note = "\n\nThe brief is long and comes in parts; this is part {i} of {n}. Refute a claim only with a quote from this part. A claim this part does not answer may be answered by another part: do not list it. List a claim under \"invented\" only if this part does not give the number, person or policy its fix uses. Leave \"missed\" and \"missing_subjects\" empty."
    got = [ask(chain, task + note.format(i=i, n=len(ps)) + f"\n\nTHE BRIEF (part {i} of {len(ps)}):\n" + p, need) for i, p in enumerate(ps, 1)]
    errs = [e for _, _, er in got for e in er]
    if any(v is None for _, v, _ in got):
        return None, None, errs, len(ps)
    num = lambda x: int(x["n"]) if isinstance(x, dict) and isinstance(x.get("n"), (int, float)) else None
    refuted = {}
    for _, v, _ in got:
        for x in v["refuted"]:
            refuted.setdefault(num(x), x)
    everywhere = set.intersection(*[{num(x) for x in v["invented"]} for _, v, _ in got])
    return got[0][0], {"refuted": [x for k, x in refuted.items() if k is not None], "invented": [x for x in got[0][1]["invented"] if num(x) in everywhere and num(x) not in refuted], "missed": [], "missing_subjects": []}, errs, len(ps)   # neither list is taken from a read in parts


def one(P, walk, rnd, name, head, claude_walks):
    out = walk / rnd / (name + ".json")
    brief_text = (walk / "briefs" / (name + ".json")).read_text()
    brief, sha = json.loads(brief_text), hashlib.sha256(brief_text.encode()).hexdigest()[:12]
    old = json.loads(out.read_text()) if out.exists() else {}
    if old.get("shape_faults") or old.get("brief_sha") != sha:
        old = {}                                         # left something out, or read a brief that has since changed: walk again
    if old.get("attack_ran") and old.get("attacker") and old["attacker"] != old.get("walker"):
        return name, "kept"
    t0, stage = time.time(), name.startswith("stage-")
    task = (stage_task if stage else person_task)(head)
    order = ["claude", "second_provider"] if claude_walks or len(task) + len(brief_text) + 300 > SECOND_PROVIDER_LIMIT else ["second_provider", "claude"]
    if old.get("walker") and "walk" in old:
        wb, r, werr = old["walker"], old["walk"], []
    else:
        wb, r, werr = ask([(n, P[n]) for n in order], task + "\n\nTHE BRIEF:\n" + brief_text, ["boxes", "extra"] if stage else ["needs", "unserved", "breaks"])
    if not r:
        return name, "walk failed: " + "; ".join(werr)[:400]
    r.setdefault("overrides", [])
    cl = claims_of(name, r, brief_text)
    ab, v, aerr, np = attack(P, head, wb, cl, brief_text)   # also when nothing was found: the other provider is asked what was missed
    text, stray, unfound = fold(brief_text), 0, 0
    for key in ("refuted", "invented"):
        for x in (v or {}).get(key, []):
            n = x.get("n")
            if not (isinstance(n, (int, float)) and 1 <= int(n) <= len(cl)):
                stray += 1
            elif key == "refuted" and (not x.get("quote") or fold(x["quote"]) not in text):
                unfound += 1                             # a quote that is not in the brief does not refute
            else:
                cl[int(n) - 1][key] = {k: x[k] for k in x if k != "n"}
    subs = [x for x in (v or {}).get("missing_subjects", []) if isinstance(x, dict) and x.get("subject") in walkmap.SUBJECTS and x.get("quote") and fold(x["quote"]) in text]   # a subject counts only with the brief's own words
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"brief": name, "brief_sha": sha, "walker": wb, "attacker": ab, "attack_ran": v is not None, "attack_parts": np, "errors": werr + aerr,
                               "seconds": round(time.time() - t0), "unmatched_verdicts": stray, "refutations_with_no_quote_in_brief": unfound,
                               "shape_faults": shape(name, r, brief), "walk": r, "claims": cl, "missed": (v or {}).get("missed", []), "missing_subjects": subs, "subjects_with_no_quote_in_brief": len((v or {}).get("missing_subjects", [])) - len(subs), "heavy": (v or {}).get("heavy", [])}, ensure_ascii=False, indent=1) + "\n")
    return name, f"walk {wb}, attack {ab}, {len(cl)} claims, {sum(1 for c in cl if c.get('refuted'))} refuted, {round(time.time() - t0)}s"


# ------------------------------------------------------------------ collect

def ckey(brief, c):
    return "|".join(str(x) for x in (brief, c.get("kind"), c.get("box") or c.get("need") or c.get("text"), c.get("on") or c.get("line") or c.get("word") or c.get("check") or c.get("where"), c.get("q")))


def round_state(walk, rnd):
    """(faults that stop the round being counted, standing claims by key, missed, providers)."""
    bad, standing, missed, who, subjects = {}, {}, 0, [], set()
    names = sorted(p.stem for p in (walk / "briefs").glob("*.json"))
    if not names:
        bad["no briefs: run briefs first"] = 1
    for name in names:
        f = walk / rnd / (name + ".json")
        if not f.is_file():
            bad["briefs not walked"] = bad.get("briefs not walked", 0) + 1; continue
        try:
            d = json.loads(f.read_text())
        except ValueError:
            d = None
        if not isinstance(d, dict):
            bad["results that cannot be read"] = bad.get("results that cannot be read", 0) + 1; continue
        sha = hashlib.sha256((walk / "briefs" / (name + ".json")).read_bytes()).hexdigest()[:12]
        for label, hit in (("results read from a brief that has since changed", d.get("brief_sha") != sha), ("briefs with no second read", not d.get("attack_ran") or d.get("attacker") in (None, "", "none")),
                           ("one provider on both reads", d.get("walker") == d.get("attacker")), ("answers with a box, a line or a check left out", bool(d.get("shape_faults")))):
            if hit:
                bad[label] = bad.get(label, 0) + 1
        who.append((d.get("walker"), d.get("attacker")))
        missed += len(d.get("missed", []))
        subjects |= {x["subject"] for x in d.get("missing_subjects", []) if isinstance(x, dict) and x.get("subject") in walkmap.SUBJECTS}   # a subject counts once a round, however many briefs name it
        for c in d.get("claims", []):
            if not c.get("refuted"):
                standing[ckey(name, c)] = c
    return bad, standing, missed + len(subjects), who


def collect(spec, rnd):
    walk = Path(spec) / "walk"
    m = walkmap.load(spec)
    bad, standing, missed, who = round_state(walk, rnd)
    if bad:
        for k, v in sorted(bad.items()):
            print(f"{v:6d}  {k}")
        print(f"{rnd} is not fit to count")
        return 1
    n = int(re.sub(r"\D", "", rnd) or 1)
    prev = round_state(walk, f"round-{n - 1}")[1] if n > 1 and (walk / f"round-{n - 1}").is_dir() else {}
    g = walkmap.gaps(m)
    kinds = lambda *ks: sum(1 for c in standing.values() if c.get("kind") in ks)
    drafts = sum(1 for b in m.boxes for h in [b] + b.get("elements", []) + b.get("tracks", []) for a in (h.get("answers") or {}).values() if isinstance(a, dict) and str(a.get("src", "")).startswith("draft"))
    prd = fold((Path(spec) / m.d.get("prd", "prd.md")).read_text()) if (Path(spec) / m.d.get("prd", "prd.md")).is_file() else None
    no_line = sum(1 for b in m.boxes for h in [b] + b.get("elements", []) + b.get("tracks", []) for a in (h.get("answers") or {}).values()
                  if isinstance(a, dict) and a.get("held") != "not needed" and not str(a.get("src", "")).startswith(("draft", "ruling")) and (prd is None or not a.get("quote") or fold(a["quote"]) not in prd))
    ruled = {fold(str(c.get("what", ""))) for c in m.d.get("cuts_ruled", [])}     # a ruling covers the proposed cut it names, and no other
    cuts_open = sum(1 for c in standing.values() if c.get("kind") == "cut" and fold(str(c.get("text") or "")) not in ruled)
    pairs = {p: who.count(p) for p in set(who)}          # both orders can occur in one round; the round names the pair that made most reads
    walker, attacker = max(sorted(pairs), key=lambda p: pairs[p]) if pairs else ("none", "none")
    size = walkmap.size(m)
    f = walk / "counts.json"
    counts = json.loads(f.read_text()) if f.is_file() else {}
    rounds = [r for r in counts.get("rounds", []) if r.get("round") != n]
    before = rounds[-1]["size"] if rounds else {k: 0 for k in size}
    cut = sum(1 for c in m.d.get("cuts_ruled", []) if c.get("round") == n)
    entry = {"round": n, "walker": walker or "none", "attacker": attacker or "none", "reads": [{"walker": w, "attacker": a, "briefs": c} for (w, a), c in sorted(pairs.items())], "new_claims_stood": sum(1 for k in standing if k not in prev),
             "W1": kinds("need", "unserved", "break"), "W2": kinds("answer", "line") + len(g), "W3": kinds("word"), "W4": max(0, cuts_open), "W5": drafts + len(m.drafts), "W6": no_line,
             "W7": sum(1 for k in standing if k not in prev), "W8": missed, "size": size, "adds": sum(max(0, size[k] - before.get(k, 0)) for k in size) + cut, "cuts": cut,
             "read": {"file": m.d.get("prd", "prd.md"), "sha": hashlib.sha256((Path(spec) / m.d.get("prd", "prd.md")).read_bytes()).hexdigest()[:12]} if prd is not None else None}
    counts.update({"outcome": m.d.get("outcome"), "roles": [{"role": p.get("name", pid), **({"waived": p["waived"]} if p.get("waived") else {"confirmed_by": p.get("confirmed_by"), "date": p.get("date")})} for pid, p in m.people.items()],
                   "rounds": rounds + [entry]})
    f.write_text(json.dumps(counts, ensure_ascii=False, indent=1) + "\n")
    for k in ("W1", "W2", "W3", "W4", "W5", "W6", "W7", "W8", "new_claims_stood"):
        print(f"{entry[k]:6d}  {k}")
    print(f"        size {size}; gaps code found in the map: {len(g)}; standing claims: {len(standing)}; wrote {f}")
    return 0


def main(argv):
    if len(argv) < 2 or argv[0] not in ("briefs", "run", "collect"):
        print(__doc__)
        return 2
    spec, walk = Path(argv[1]).expanduser(), Path(argv[1]).expanduser() / "walk"
    if argv[0] == "collect":
        return collect(spec, argv[2])
    m = walkmap.load(spec)
    B = briefs(m)
    if argv[0] == "briefs":
        out = walk / "briefs"
        if "--check" in argv:
            stale = [k for k, v in B.items() if not (out / k).is_file() or (out / k).read_text() != v] + [p.name for p in out.glob("*.json") if p.name not in B]
            print("stale: " + ", ".join(stale) if stale else "up to date")
            return 1 if stale else 0
        out.mkdir(parents=True, exist_ok=True)
        for p in out.glob("*.json"):
            if p.name not in B:
                p.unlink()
        for k, v in B.items():
            (out / k).write_text(v)
        print(len(B), "briefs:", ", ".join(f"{k[:-5]} {len(v) // 1000}k" for k, v in B.items()))
        return 0
    rnd = argv[2]
    stale = [k for k, v in B.items() if not (walk / "briefs" / k).is_file() or (walk / "briefs" / k).read_text() != v]
    if stale:
        print("briefs are older than the map; run `walkrun.py briefs` first:", ", ".join(stale))
        return 1
    names = sorted(k[:-5] for k in B)
    if "--only" in argv:
        names = [a for a in argv[argv.index("--only") + 1:] if not a.startswith("--") and not a.isdigit()]
    unknown = [n for n in names if n + ".json" not in B]
    if unknown:
        print("no such brief:", ", ".join(unknown), "· the briefs are:", ", ".join(sorted(k[:-5] for k in B)))
        return 2
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 6
    P = providers()
    head = f"{m.d.get('product', 'The product')} is described below as a map in words. Nothing is built and no picture is to be drawn. This is {rnd.replace('-', ' ')} of a loop."
    failed = 0
    with cf.ThreadPoolExecutor(jobs) as ex:
        for name, msg in ex.map(lambda n: one(P, walk, rnd, n, head, "--claude-walks" in argv), names):
            print(time.strftime("%H:%M:%S"), name, msg, flush=True)
            failed += msg.startswith("walk failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
