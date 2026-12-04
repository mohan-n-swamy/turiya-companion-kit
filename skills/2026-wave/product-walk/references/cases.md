# product-walk: four test cases (A21)

Each case says what the skill should do, then walks the skill's text against it.
"Text" means this skill's `SKILL.md`, `references/walk.md`, `references/principles.md` and `references/outputs.md`, and steps 3d, 3e and "Where to start" of `manuf-product-design`.
These are read-throughs of the text. Since they were written, two things ran for real on 2026-11-23: two readers followed the skill by hand on a small feature and on a field product with an outside party, and one round of `tools/walkrun.py` ran on real models. `walk.md` section 13 holds what the two readers settled.
Test names below are in two places: `scripts/tests/test_walk_check.py` is in the dotclaude repo beside `walk-check.py`; `tools/tests/` is in this skill.

## Case 1: a small feature (happy path)

**Given.** "Add saved searches to the dashboard." No PRD yet. Two actors (analyst, team lead). Four steps. The product has no principles file.

**The skill should.**

1. Start at Phase 0 step 0, write the PRD, and review the draft with the owner. No lock yet.
2. Write flows, entities and actor catalogues for two actors.
3. Write a principles file: parts B to D as they stand, part A from what the owner ruled.
4. Fill two person sheets and four step sheets itself, in one sitting, each check with a quote.
5. Send every "no", failed word and proposed cut to the other provider in one call, with the sheets and the PRD text inside the prompt.
6. Drop what is refuted with a quote found in the text. Put what stands to the owner: fixes as drafts, the rest as questions.
7. Re-read after the fixes, then once more. Write every round to `walk/counts.json`. When `walk-check.py` exits 0, recommend lock. Start step 4 only after the owner locks.

**The text says.**

| Step | Where | Holds? |
|---|---|---|
| 1 | "Where to start", row 1 | yes |
| 2 | Phase 0 steps 3a to 3c | yes |
| 3 | `principles.md` section 1: "If the product has none yet, parts B to D apply as they stand" | yes |
| 4 | Step 3d "Scaling"; `walk.md` section 9: "The session is the reader and writes the sheets itself" | yes |
| 5 | `walk.md` section 9: "One call to the other provider attacks every 'no', failed word and proposed cut, with the sheets and the source text inside the prompt" | yes |
| 6 | `walk.md` sections 6 and 7 | yes |
| 7 | `walk.md` section 9: "The usual small walk is three rounds"; step 3e: "On exit 0, recommend lock"; step 3d: "step 4 does not start until the counts are zero" | yes |

**Edge inside this case.** Round 1 finds five gaps and round 2 finds none. That is not done: `walk-check.py` exits 1 until a third round also finds none (`test_one_dry_round_after_findings_is_not_done`).

**Second edge.** The other provider is out of quota. The text: `walk.md` section 9, "say the second read did not happen", and W8 stays open. The skill must not report the walk as done. The check agrees: a round with no attacker named, or with one provider on both reads, makes `walk-check.py` exit 1 (`scripts/tests/test_walk_check.py`, `test_attacker_not_named` and `test_same_provider_is_not_a_second_read`).

## Case 2: a product-sized PRD that already exists (edge case)

**Given.** A PRD written by someone else, adopted, not locked. The owner has made about two hundred rulings on it. Twenty-one roles. Seven life stages. This is a real product's shape.

**The skill should.**

1. Not rewrite the PRD. Not ask the owner to lock it yet.
2. Write TRACE rows from the PRD and from each ruling.
3. Write the principles file from the rulings and have the owner lock it.
4. Build the map of the PRD: flows, entities, actors. Mark each ruling with its id and each of its own choices as a draft.
5. Run the walk at size: briefs cut from the map, one provider walks, another attacks, counts printed by a tool, one pending file.
6. Put standing claims to the owner in piles, cuts after a whole-model check, overrides as a list he can reverse.
7. Loop until the eight counts are zero and two rounds find nothing new. Then recommend lock. The owner locks.
8. Slice for design: a thin path first, one stage or state end to end, one pack per slice.

**The text says.**

| Step | Where | Holds? |
|---|---|---|
| 1 | "Where to start", row 2: "Do not rewrite the PRD."; "An adopted PRD is not a locked PRD." | yes |
| 2 | "Where to start", row 2: "with the PRD and each ruling as TRACE rows" | yes |
| 3 | Step 3d "Principles first"; `principles.md` sections 1 and 2 | yes |
| 4 | "Where to start", row 2 and the two lines under the table; `principles.md` B4 | yes |
| 5 | `walk.md` sections 9 and 10 | yes: `tools/walkrun.py` runs it; it has run on one small map only (`map.md` section 5) |
| 6 | `walk.md` section 7 | yes |
| 7 | `walk.md` section 8; step 3d "The walk comes before lock gate #1, for every PRD"; step 3e | yes |
| 8 | "Where to start", the slicing paragraph | yes, with a limit: no slice pack has been built this way |

**Edges inside this case.**

- A person must approve a cost. The estimate comes from an outside party. A screen asks the outside party for it, and the approval screen does not show it. The text: `walk.md` section 4, part 4.6, "a box whose screen does not show it" is a "no", and "A person with no login, an outside party, still gets a sheet". It counts in W2.
- A reader proposes to overrule a ruling. The text: `walk.md` section 5 (report it, do not follow it silently) and section 7 (the lead session judges, the owner can reverse). On a real product 19 of 30 such rulings stood.
- A reader of one part of a role calls a screen unused. The text: `walk.md` section 7, "Check every cut against the whole model first".
- `pr-faq.md` does not exist. The text: "Where to start" says it is still written, from the PRD, because the validator checks both stamps.

## Case 3: a worker that cannot read its brief (failure case)

**Given.** Either of two faults. (a) The walk prompt names the brief by path, and the worker runs with tools off. (b) The prompt for the second provider is 108,000 characters, and its CLI cuts the middle out.

**What goes wrong if nothing catches it.** The worker stops with no answer, or answers from general knowledge or from the cut text. Its "no"s are false gaps. Worse, as an attacker it lets real claims stand or drops them on a quote that is not there. Nothing in the answer says the brief was not read.

**The skill should.**

1. Never send the fault: the brief's text is inside the prompt, and the prompt's length is measured before it is sent.
2. Split a prompt over 90,000 characters, or send it to Claude whole.
3. Catch a bad answer: one with a job, a step or a check left out is walked again, never read as held.
4. Catch a false quote: a quote is matched against the brief before a claim is dropped.
5. Throw away any result made from a cut prompt and read again.

**The text says.**

| Step | Where | Holds? |
|---|---|---|
| 1 | Step 3d "Workers run with tools off"; `walk.md` section 2 and L1; section 10 "Before any prompt is sent" | yes |
| 2 | `walk.md` section 10 "The 90,000 cap" and L2 | yes |
| 3 | `walk.md` section 6: "A left-out check is not answered. It is never read as held"; section 10 "Resume" | yes |
| 4 | `walk.md` section 6: "A quote that is not in the brief is not a quote" | yes, added here; a real product's tools did not do this |
| 5 | `walk.md` section 10: "A result made from a cut prompt is not a read" | yes |

**What the check catches.** An answer that left out a count cannot pass as zero: `walk-check.py` fails a round with a missing count (`test_missing_count_is_not_zero`).

**What the text cannot catch.** A worker that read nothing and still returned every job, every check and only "no"s with no quotes passes steps 3 and 4. The second read is the only guard: the attacker, on another provider and with the brief inside its own prompt, refutes those "no"s with quotes. This is why a round with no second read is never counted.

## Case 4: a walk that passes the counts and misses the programme (a real product, 2026-11-24)

**Given.** The walk exited 0 on all eight counts. The owner locked the PRD. The same day, on seeing the screens, he found fourteen gaps himself. Gaps 3 and 14 are from the second provider and the lead session, not from the user's words. All fourteen are from one large product.

**The skill should now.** Hold each gap as below. Test names are the ones the tool builder adds to `tools/tests/`; a gap marked text-only has no test.

| Gap | What the skill should now do | Where the text or tool says it | Holds? |
|---|---|---|---|
| G1 | Walk the programme as a subject: how many at each stage, against plan, pipeline, capacity, cycle time, cost, risks. | `product_questions.programme`, `map.md` section 3; `test_gap1_subject_left_open` | yes, by test |
| G2 | Ask every reader, in the flow or watching, for the first question and the next few. Show an empty stage-by-role cell. | `product_questions.readers`; `readers.md` (`outputs.md` section 12); `test_gap2_reader_matrix_shows_an_empty_cell` | yes, by test |
| G3 | Give every measure a definition, a denominator, a threshold with its keeper, and a way to the records. | `boxes[].tracks[].measure`, `map.md` section 3; `test_gap3_measure_without_definition_or_setter` | yes, by test |
| G4 | Walk the life of master data (approve, applies from, in flight, correct, renew, retire) and fail a box that keeps none of it current. Ask the same of feeders outside Settings. | `master_data[].life`, `boxes[].keeps`, `product_questions.feeders`, `map.md` section 3; `test_gap4_master_data_nobody_can_save_and_no_life` | yes, by test |
| G5 | Name a capture surface and a key per kind of master data; `master-data.md` shows both. | `master_data[].key` and `capture`; `outputs.md` sections 1 and 5; `test_gap5_master_data_key_and_capture` | yes, by test |
| G6 | Name one dossier screen per main entity, with history, issues, documents, compliance and who may see what; code checks the screen and the homes. | `entities[]`; `outputs.md` section 5; `test_gap6_dossier_answered_and_no_entity` | yes, by test |
| G7 | Give each stage a start, a limit, an expected date and an actual, and say who sets the plan and how a person sees where things wait. | `stages[].time`, `product_questions.time`; `test_gap7_stage_time` | yes, by test |
| G8 | Show the ordered hand-offs inside a stage, each with a sender and a receiver. | `boxes[].out[]` check; `handoffs.md` (`outputs.md` section 11); `test_gap8_handoff_with_no_receiver` | yes, by test |
| G9 | For every upload, name who checks it, where, and where the whole set shows with what is owed. | `elements[].upload`, `map.md` section 3; `test_gap9_upload_with_no_checker` | yes, by test |
| G10 | Make one checklist per person, stage by stage, by code. | `checklists.md` (`outputs.md` section 10); `test_gap10_checklist_per_person` | yes, by test |
| G11 | Size every claim that stood by the worst that can happen (money lost, a record lost, work stuck, or nothing much). Only the first three earn a designed path. | `walk.md` section 7 and the attacker's brief; text only, the reviewer is the guard | text only; guarded by the reviewer |
| G12 | Say that the freeze on needs binds readers and never the owner. A need he states after the lock is a dated revision. | `walk.md` section 5, `principles.md` section 6, `SKILL.md` rules; text only, the reviewer is the guard | text only; guarded by the reviewer |
| G13 | Answer or mark "not needed" each of the eleven subjects, and ask the attacker for a missing subject in every round. | `product_questions`, `map.md` section 4 (W2); `walk.md` section 6; `test_gap13_not_needed` | yes, by test (the every-round ask is text; `test_the_attack_prompt_names_the_eleven_subjects_with_or_without_claims` checks it is in the prompt) |
| G14 | Move a replaced PRD line to `ruling:<id>` and out of the quoted list. Hold keepers in the map only. | `map.md` section 3 "An answer"; `boxes[].keeps`; text only, the reviewer is the guard | text only; guarded by the reviewer |

**What the text cannot catch.** A subject outside the eleven. Nine came from one product and two from a second (case 5). A walk of a product with a twelfth subject, for example a regulator's audit trail or a billing cycle, still passes every count if no reader raises it. The attacker is asked for a missing subject every round, and that is the only guard. None of the new checks had run on a real product map until case 5.

## Case 5: a second product of a different shape (an IT asset tracker, 2026-11-25)

**Given.** An IT asset management tool, built and live. Its staff is small. It keeps assets, requests, seats and budgets. Two of its master lists are kept in other systems. One stage of it is mapped: 9 boxes, 22 elements, 6 people. The other stages are not mapped yet. The first run of the check gave 179 gaps, about 70 of them true.

**The skill should.**

1. Answer the eleven subjects in neutral words, with nothing in them that only fits a store-opening tool.
2. Mark what does not apply "not needed" with a reason, in one line.
3. Map one slice and check it without false alarms from the part not yet mapped.
4. Accept a system as the keeper of a list another system holds.
5. Ask for the two subjects the first product never raised: who may do what by which rule, and every way a thing leaves besides the normal close.

**The text and the tool hold.**

| Step | Where | Holds? |
|---|---|---|
| 1 | `walk.md` section 13; `SUBJECTS` and `PRODUCT` in `walkmap.py`; `test_the_attack_prompt_names_the_eleven_subjects_with_or_without_claims` | yes, by test |
| 2 | `map.md` section 3; `test_the_eleven_subjects_and_nineteen_keys` | yes, by test |
| 3 | `map.md` sections 3 and 5; `test_itam_a_slice`; `test_itam_boxes_on_one_screen_share_one_sheet`; `test_itam_a_measure_with_no_threshold_needs_no_setter` | yes, by test |
| 4 | `map.md` section 3 (`master_data[].keeper`); `test_itam_a_system_as_keeper` | yes, by test |
| 5 | `rules` and `exits`, `walk.md` section 13; `test_the_eleven_subjects_and_nineteen_keys` | yes, by test that a missing answer is a gap; whether the answer is true is for the readers |

The outputs were also wrong on this map: a "None", a heading with nothing under it, a stage id as receiver, a raw master data id. Each has a test named `test_itam_...` in `test_walkmap.py`.

**What the text cannot catch.** A subject outside the eleven. Two products is a small sample, and both are record-and-workflow tools run by a small staff. A product of another kind, such as a consumer app or a real-time system, may need a twelfth subject. No reader and no second provider ran on this product, and only one stage was mapped.
