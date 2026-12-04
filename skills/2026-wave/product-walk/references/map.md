# The map: one file that holds the whole product

Loaded by the `product-walk` skill before the map is written. The map is used at every size. The tools are in `tools/`.

## 1. The answer

A big product is held in one file, `walk/map.json`, with a fixed shape.
Code reads it and does three things no reader has to do:

- **It finds the gaps that follow from the map alone.** An element nobody brings. An element brought and never used. A missing screen. Master data with no keeper, no capture surface or no life. A measure with no definition or no keeper of its threshold. A stage with no time lines. An upload nobody checks. A main entity with no dossier. A hand-off with no receiver. A subject of the eleven left open. A person whose flow has a break. An answer left open. On a big product most gaps are of this kind, and code finds all of them, every time.
- **It makes every output.** The boxes, each person's flow, the charts, the user stories, the screen list, the master data list, the must-not list, a checklist per person, the hand-offs in each stage and the readers matrix. None is written by hand, so none can disagree with the map.
- **It cuts the map into briefs and runs the readers.** One provider walks each brief and a different one attacks, with every quote matched by code.

Readers are kept for what needs reading: whether an answer really answers its question, the nine lines of a step sheet, and the five words.

A small feature uses the map too. It is a short file, and it saves writing each fact again in every output. What changes with size is only who reads: one session in one sitting, or many readers through `walkrun.py`.

## 2. The commands

```
python3 tools/walkmap.py check   <spec>          every gap code can find; exit 1 if any
python3 tools/walkmap.py counts  <spec>          the size of the map and the gaps by kind
python3 tools/walkmap.py build   <spec>          write the outputs under walk/
python3 tools/walkmap.py build   <spec> --check  exit 1 if an output was edited by hand or is older than the map

python3 tools/walkrun.py briefs  <spec>          cut the map into briefs (--check: exit 1 if stale)
python3 tools/walkrun.py run     <spec> round-1  walk and attack every brief [--only <brief> ...] [--jobs N] [--claude-walks]
python3 tools/walkrun.py collect <spec> round-1  check the round, print the counts, add the round to walk/counts.json

python3 ~/.claude/skills/product-walk/tools/walk-check.py <spec>   is the walk done?
```

`walkrun.py` needs the `claude` command (for Claude) and, for the second reader, a command of your choice in `WALK_SECOND_PROVIDER_CMD` that reads a prompt on stdin and prints one answer (the second reader; the runner discards any result where one provider made both reads, so without that command a run cannot complete).

**One round, in order:** `walkmap.py check` and fix what code found · `walkrun.py briefs` · `walkrun.py run` · `walkrun.py collect` · sort what stood (`walk.md` section 7) and change the map · `walkmap.py build`. Then the next round. A stopped run is started again with the same command: finished briefs are kept.

## 3. The shape

Every id is a string. Every list may be empty. A name used in two places must be written the same way in both.

```json
{
 "product": "expense approval",
 "prd": "prd.md",
 "outcome": {"metric": "days from claim to payment", "baseline": 14, "target": 4, "unit": "days"},
 "principles":  [{"id": "P1", "text": "...", "src": "the owner's ruling R-2"}],
 "house_rules": [{"id": "H1", "rule": "...", "src": "..."}],
 "must_not": [{"id": "N1", "text": "let a manager approve their own claim", "why": "...", "ruled_by": "R-3",
               "refused_at": ["1.2"], "screen_says": "You cannot approve your own claim."}],
 "people": [{"id": "manager", "name": "Manager", "context": "at a desk, between meetings",
             "needs": ["know what waits on me today"],
             "confirmed_by": "a named holder of the role", "date": "2026-11-20"}],
 "screens": [{"id": "s_approve", "name": "Approve claim", "device": "desk"}],
 "master_data": [{"id": "md_limits", "name": "Approval limits by grade", "row_holds": "grade, limit",
                  "keeper": "clerk", "screen": "s_limits",
                  "key": "grade", "capture": "form",
                  "life": {"approve": {"text": "head signs a change"}, "applies_from": {"text": "next claim"},
                           "in_flight": {"text": "claims open keep the old limit"}, "correct": {"text": "clerk edits, head signs"},
                           "renew": {"held": "not needed", "reason": "no expiry"}, "retire": {"text": "closed grade stays on old claims"}},
                  "first_load": {"who": "...", "source": "...", "check": "..."},
                  "when_missing": "says the limits are not loaded and who owes them"}],
 "requirements": [{"id": "PRD-1", "text": "a manager approves each claim", "boxes": ["1.2"]},
                  {"id": "PRD-2", "text": "claims are paid weekly", "ruled_out": "R-7: payment stays outside the tool"}],
 "product_questions": {"record": {"text": "..."}, "load": {...}, "adoption": {...}, "carry_over": {...}, "access": {...},
                       "offline": {"held": "not needed", "reason": "desk use only"}, "privacy": {...}, "language": {...}, "waiting": {...}, "cost": {...},
                       "programme": {...}, "readers": {...}, "measures": {...}, "feeders": {...}, "rules": {...}, "exits": {...},
                       "dossier": {"held": "not needed", "reason": "one claim is the whole record"}, "time": {...}, "evidence": {...}},
 "entities": [{"id": "e_claim", "name": "Claim", "screen": "s_claim",
               "homes": {"history": {...}, "issues": {...}, "documents": {...}, "compliance": {...}}, "sees": {...}}],
 "stages": [{"id": "1", "name": "Claim to approval", "why": "a claim is not paid until a manager has seen it", "answers_for": "clerk",
             "starts": "...", "closes": "...",
             "time": {"start": {...}, "limit": {...}, "expected": {...}, "actual": {...}, "plan_set_by": {...}},
             "in":  [{"element": "receipt photo", "from": "the employee"}],
             "out": [{"result": "approved claim", "to": "payment"}]}],
 "boxes": [{"id": "1.2", "stage": "1", "person": "manager", "act": "approve or return the claim",
            "kind": "decision", "screen": "s_approve",
            "answers": {"why": {"text": "...", "src": "prd", "quote": "the PRD's own words"},
                        "who": {...}, "what": {...}, "when": {...}, "where": {...}, "how": {...}, "how_much": {...}},
            "keeps": ["md_limits"],
            "elements": [
              {"id": "1.2a", "name": "claim",          "source": "carried",  "from_box": "1.1"},
              {"id": "1.2b", "name": "approval limit", "source": "master",   "master": "md_limits"},
              {"id": "1.2c", "name": "over the limit", "source": "computed", "from": ["amount", "md_limits"]},
              {"id": "1.2d", "name": "reason",         "source": "bring",    "by": "manager", "screen": "s_approve", "answers": {...}},
              {"id": "1.2e", "name": "receipt photo",  "source": "other",    "by": "clerk", "screen": "s_claim", "answers": {...},
               "upload": true, "checked_by": "manager", "checked_on": "s_approve", "set_on": "s_claim"}],
            "tracks": [{"id": "1.2t", "person": "head", "what": "claims over the limit", "view": "s_status", "answers": {...},
                        "measure": {"counts": {...}, "over": {...}, "bad_when": {...}, "set_by": "md_limits", "records": {...}}}],
            "out": [{"result": "approved claim", "to": "payment", "label": "approved"},
                    {"result": "returned claim", "to_box": "1.1", "label": "returned with reason"}],
            "sheet": {"lines": {"who_where": {"text": "..."}, "brought": {...}, "shows": {...}, "says": {...}, "does": {...},
                                "taps": {...}, "next": {...}, "revision": {...}, "wrong": {...}},
                      "words": {"lean": {"pass": true, "line": ""}, "simple": {...}, "elegant": {...}, "efficient": {...}, "thoughtful": {...}}}}],
 "cuts_ruled": [{"what": "the second finance check", "ruled_by": "R-9", "round": 2}]
}
```

**How an element gets into a box (`source`).**

| `source` | Meaning | It needs |
|---|---|---|
| `bring` | The person in the box fills it in. | `by` (the same person), `screen`, seven `answers` |
| `other` | Another person brings it. | `by`, `screen`, seven `answers` |
| `master` | A computation or a choice here reads master data. | `master`: an id in `master_data` |
| `computed` | The tool works it out. | `from`: the elements and master data it is computed from |
| `carried` | It came from an earlier box. | `from_box`: a box earlier in the order of work |

**An answer.** `{"text": "...", "src": "...", "quote": "..."}`.

- A PRD line the owner later replaced: its answer's `src` becomes `ruling:<id>`, and the old quote leaves the quoted list, so the quote match stops failing. A keeper changed anywhere else after the lock is changed in the map first (gap 14).
- `src` says where it came from: `prd` with the PRD's own words in `quote`; `ruling:<id>` for an owner's ruling; `draft:<id>` for the map's own choice, which the owner has not ruled on.
- `{"held": "not needed", "reason": "..."}` is an answer. "Not needed" with no reason is open.
- A plain string is taken as the text of an answer with no source.

**New since 2026-11-25.** Each is a gap, counted in W2, when it is missing. Each takes `{"held": "not needed", "reason": "..."}` where it is an answer, so a small feature pays one line. Gap numbers are those of the 2026-11-24 list from a real product.

| Field | What it needs | Gap |
|---|---|---|
| `product_questions`: `programme`, `readers`, `measures`, `feeders`, `dossier`, `time`, `evidence`, `rules`, `exits` | An answer each, like the ten. An open one is a gap. | 13, 1, 2 |
| `master_data[].key` | What makes one row unique. | 5 |
| `master_data[].keeper` | A person id. Or `system:<name>` where another system keeps the entry. Then the entry needs no person keeper, no box that keeps it, no life lines, no `shares_screen` and no screen. It still needs `key`, `capture`, `first_load` and `when_missing`: what a box shows when the feed is empty still matters. Outputs print the system's name. | 4, 14 |
| `master_data[].capture` | `form`, `upload` or `system:<name>`. For `upload`, `row_holds` names the columns. Two entries kept on one screen each need `shares_screen` with the reason; two uploads on one screen is a gap whatever the reason. | 5 |
| `master_data[].life` | Six answers: `approve`, `applies_from`, `in_flight`, `correct`, `renew`, `retire`. | 4 |
| `boxes[].keeps` | The master data ids this box keeps current. Each master entry needs one box that keeps it, whose person is its keeper, unless `capture` starts with `system:` or the keeper is `system:<name>`. The map is the one source for keepers. | 4, 14 |
| `boxes[].tracks[].measure` | `counts`, `over`, `bad_when`, `records`, and `set_by` (a person id or a master data id). Or one "not needed" with a reason. A count that is only described has no threshold: when `bad_when` is "not needed" with a reason, `set_by` is not asked. | 3 |
| `stages[].time` | Five answers: `start`, `limit`, `expected`, `actual`, `plan_set_by`. | 7 |
| `boxes[].elements[].upload` | `true` for a photo, document or checklist a person uploads. An element a person brings whose name reads like one (photo, document, checklist, certificate, upload) must say `true` or `false`. Then `checked_by` (person), `checked_on` (screen), `set_on` (screen where the whole set shows with what is owed). | 9 |
| `entities[]` | `id`, `name`, `screen`, four `homes` (`history`, `issues`, `documents`, `compliance`) and `sees`. Each home takes "not needed" with a reason. An entity may list more homes under its own keys: each needs an answer, and the dossier section of `screens.md` prints every home listed. May be empty only if `dossier` is "not needed". | 6 |
| `boxes[].out[]` | Each item has `to` or `to_box`. | 8 |

Gaps 3 and 14 came from the second provider and from the lead session, not from the user's words.

**Version 2: the edge and the event list.** Top-level lists, all optional so old maps load. Each check is in `CHECKS` in `tools/walkmap.py` with its source; a gap from one starts with `[id]`. A map with neither list pays one gap, `[Y-E]`, not one per box.

| Field | What it needs | Check |
|---|---|---|
| `outside[]` | `id`, `name`, `kind` (`role`, `organisation` or `system`; a role or organisation, never a named person), `ruled_by` (the owner's ruling id, or `draft:<id>`), and `supplies`, `arrives`, `when_late_or_wrong`. No box has an outside id as its person. | Y-E5 |
| `events[]` | `id`, `what`, `from` (an outside id, or `time` with `schedule`), `detected_by` (the element a responding box takes in; not needed for a timed event), `responses` (box ids), `non_event` (`{"text"}`, or "not needed" with a reason; asked of events from an outside party). | Y-E3, Y-E4, Y-E6 |
| the edge | Derived, not written: every element a box takes from an outside id (`fills`), and every `out` whose `to` is an outside id. Each element in is used by a box an event's response reaches (`to_box` links followed), or names an event's `detected_by`. Each thing out leaves a box an event's response reaches. | Y-E1, Y-E2 |

**Version 2: tracing.** Each element of a box may carry `fills`: one of `{"box": id}`, `{"tank": id}`, `{"outside": id}`. The old `source` still traces: `carried` with `from_box` is filled by that box, `master` by that master entry (a tank). `computed` is made inside the box from its own inputs. `bring` and `other` are brought by a person, and the trace goes on: they need `fills` too.

| Field | What it needs | Check |
|---|---|---|
| `elements[].fills` | Exactly one of box, tank, outside, and the target exists. A brought element with none is a gap: "brought by P, and what fills it for them is not said". | M-1 |
| `master_data[].first_load.source` | An outside id, or `{"outside": id}`. Free text is a gap. | M-1 |
| `outside[].ruled_by` | Missing, or `draft:<id>`, makes the party a draft: not a gap, a `DRAFT [M-2]` line in `check` and `outside_drafts` in `counts`. Only the owner rules "outside". | M-2 |
| a chain | Each box that fills an input must take in something, or be listed in an event's `responses`; else the chain stops there. A cycle (work returned) is not an error. A box outside the `slice` is counted in the not-checked number. Not run when no event is drawn: `[Y-E]` stands for it. | M-3 |
| a box | With inputs, it has an `out` (Y-9a, "black hole"). With an `out`, it has an input or is an event's response (Y-9b, "spontaneous generation"). | Y-9a, Y-9b |

An event's response has an effect: its box has an `out`, or `keeps` a master entry (a tank).

**Version 2: tanks and the dictionary.** `tanks[]`, `dictionary[]`, `boxes[].writes` and `boxes[].reads`, all optional so old maps load. Every `master_data` entry is already a tank of kind master; it is not asked for twice. The old `keeps` is a write to a master tank; an element with `source: "master"` is a read.

| Field | What it needs | Check |
|---|---|---|
| `tanks[]` | `id`, `name`, `holds` (an entity id, `link:<entity>-<entity>`, or `master`), `shared_with` (an outside id, optional). A declared tank needs a box that writes it (`writes`, or old `keeps` for a master tank) and a box that reads it (`reads`, or `source: "master"`), unless `shared_with` names an outside party, when one side may be outside. A non-master `holds` names an entity, or two entities that exist; every entity has a tank. | Y-9c, Y-8 |
| `dictionary[]` | `name`, `is` (what it is, with its unit), `part_of` (another entry, optional). Every element name and every tank a box uses is in the dictionary. A map with no `dictionary` at all pays one gap, not one per name. | Y-1 |
| `boxes[].writes`, `boxes[].reads` | Tank ids this box writes or reads, alongside `elements[].name` and `source: "master"`. | Y-1 |
| a dictionary entry | Used by a box element's name, a tank (id or name), an entity attribute, or named in another used entry's `part_of`. One used nowhere is a ghost, a proposed cut. | Y-2, Y-7 |
| `entities[].attributes` | Names of the entity's fields. Each is a dictionary entry. | Y-10 |
| an element name | Differs from a dictionary name only by case, spacing or a plural 's': one dictionary entry naming both, not two names. | Y-9 |
| `boxes[].elements[].sets`, `boxes[].elements[].reads_attr` | `<entity>.<attribute>`. Every attribute is set by some box and read by some box; set and never read is the upload nobody checks. | Y-12 |
| `boxes[].creates`, `boxes[].ends` | Entity ids this box creates or ends. Some box creates each entity and each link (`entities[].links[].to`), and some box ends it; `entities[].never_ends` with a `held`/`reason` answers the ends half and is printed as a question for the owner, not a gap. A link needs a box that creates or ends either end. | Y-11 |
| `entities[].states` | `code` (an integer, unique within the entity), `name`. Every state but the first is reached by some `moves[].to`. | Y-14 |
| `entities[].moves` | `from`, `to` (state codes), `by` (a box id, or `event:<event id>`), `effect` (a `result` or `label` the box, or one of the event's response boxes, has in its `out`). An entity with `states` and no `moves` is a gap; a move's `by` names a box or event that exists. | Y-13, Y-14, Y-15 |
| `boxes[].moves_no_state` | The reason a `decision` box with more than one `out` label moves no entity's state. Without it, such a box is a gap, unless the whole map has no entity with `states`. | Y-13 |
| `entities[].roles` | `{"<role>": "<letters from CRUD>"}`, the role's allowed create/read/change/end on this entity. Compared with what boxes of that role actually do (`creates`/`ends`, `sets`/`reads_attr`, reading a tank that holds the entity): a letter `roles` allows and no box gives is a gap, a letter a box gives that `roles` does not allow is a gap (only when the entity declares `roles` at all), and an entity no role can read is a gap. A role declared in some entity's `roles` that touches no entity at all is a question for the owner, not a gap. | C-1 |

**Version 2: step sheets.** `boxes[].opens` and the top-level `sheets[]`, both optional so old maps load.

| Field | What it needs | Check |
|---|---|---|
| `boxes[].opens` | The id of the smaller stage or figure this box is detailed in. A box with a `sheet` and `opens` both is a gap; a box with neither is the older "no step sheet" gap, not a second line. | Y-3 |
| `sheets[]` | `{"box": "<id>", ...}`, the same shape as a box's own `sheet`, kept at the top level instead. Its `box` must be a box in the map. Boxes that share a screen share a sheet, so one with neither its own `sheet` nor an entry here is fine when another box of its screen has one. | Y-4 |
| a box's sheet, against the box | Every element of the box is named in the sheet's `shows` line; every result in the box's `out` is named in the sheet's `next` or `does` line. At most one line per box, listing what is missing. | Y-5 |
| a `computed` element's `from` | Each name is an element of the same box, a tank or master data the box reads (`reads`, `keeps`, or an element with `source: "master"`), or a dictionary entry whose `part_of` is one of those. | Y-6 |

**The owner's pile.** `check` prints a Classes section first: one line per class, which is a check id (or the old kind of gap) on one kind of message, with its count, up to three examples and what settles it. At most `class_cap` classes print (a top-level number, default 12), largest first, then "and N more classes". The lines follow. `check --classes-only` prints the classes and the count and no lines.

**A slice.** A product too big to walk whole is mapped one slice at a time. The top-level `"slice": ["2"]` lists the stage ids mapped in full. While it is set, these are not gaps, because the rest is not yet mapped: a stage outside the slice that holds no box, has no `time` block or has no why; a PRD requirement that reaches no box; master data that no box reads or keeps; a must-not refused at an id that is not in the map. `check` ends with one line saying how many checks were not made because of the slice and that the walk is not done while a slice is set. `counts` shows the same number as `not_checked_because_of_slice`. Take the slice out of the map when the whole product is mapped.

**Boxes on one screen share one sheet.** A box with no `sheet` is not a gap when another box on the same screen has one.

**A box the tool does alone** has `"person": "tool"` and no `screen`. It needs no step sheet, and no who or where.
**A person who only watches** has `"only_tracks": "<the ruling that says so>"`.
**A person the owner waives** has `"waived": "<the reason>"` in place of `confirmed_by` and `date`.

## 4. What code counts, and what readers count

| Count | Who counts it | How |
|---|---|---|
| W1 | readers | Checks not held on a person's needs, needs no row serves, and breaks, after the attack. In one sitting: the "no"s in `backward.md`. |
| W2 | both | Every gap `walkmap.py check` finds (now also an open subject, a missing life, key, capture, measure, time line, upload check, dossier or hand-off receiver; no new count), plus each answer and each step sheet line the readers found not held, after the attack. One for each answer or line, not one per row. In one sitting: the gaps, plus the "no"s in `forward.md`. |
| W3 | readers | Words failed, after the attack. In one sitting: the failed words in `forward.md`. |
| W4 | both | Proposed cuts that stood and that the owner has not ruled. A ruling in `cuts_ruled` covers a proposed cut when its `what` is that cut's own text. |
| W5 | code | Answers whose `src` is a draft. |
| W6 | code | Answers with no source, or whose `quote` is not found in the PRD file. Answers from a ruling or a draft are not counted here. The other direction is a gap in W2: a PRD requirement in `requirements` that reaches no box and that no ruling drops. |
| W7 | code | Claims that stand this round and did not stand in the round before. |
| W8 | readers | What the attackers listed as missed, until each is taken into the map or answered. Plus each of the nine subjects an attacker named with the brief's own words as not answered, once a round, however many briefs name it. A subject named with no quote found in the brief is dropped. |

`walkrun.py collect` writes these, the size of the map, the adds and the cuts into `walk/counts.json`, with the outcome and each person's confirmation taken from the map. It also records which PRD file the round read and its hash.
`walk-check.py` reads that file. It does not read the map.

## 5. Limits

- A slice leaves checks out. Its count is printed, and the walk is not done while a slice is set. The checks of the stages outside it have not been made, so a clean check on a slice says nothing about them.
- A single box longer than about 80,000 characters cannot be attacked by the second provider whole or in parts. Cut the box smaller in the map.
- Code cannot tell whether an answer is true. It can tell that an answer is missing, has no source, or quotes words the PRD does not hold.
- The readers judge the map's words, not the product in use. The checks against the world in `walk.md` section 8 are for that.
- First run on real models on 2026-11-23, on one small map of two boxes: one provider walked, Claude attacked, one made-up quote was caught. It has not yet run on a product-sized map.
- Two of four dry runs of the skill's text that day were stopped by the author's own tooling and tested nothing. The other two walked a case each, by hand, before the map was the default.
- Not known: all 14 gaps behind the 2026-11-25 changes come from one large product (a real product). Whether a small one-sitting walk has them is not known.
- Not known: none of the new checks has run on a real product map.
- Tested on a second product on 2026-11-25 (`walk.md` section 12): one stage of an IT asset tool, 179 gaps, about 70 true. The false alarms are closed by the system keeper, the measure with no threshold, the shared sheet and the slice. Still not known: how the tools do on a product that is not a record-and-workflow tool run by a small staff.
