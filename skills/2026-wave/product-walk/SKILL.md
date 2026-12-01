---
name: product-walk
pillar: rigor
description: |
  Think a product through, element by element, before any screen is drawn. Feed it the needs, the users and their context, and the flow. It maps every box (each stage, and each decision or action inside it), every element in it, who brings it and who uses it, on which screens, with seven answers each: why, who, what, when, where, how, how much. It lists the master data and its life, answers eleven named subjects, pivots the map around each person, walks backwards from each person, has a second provider attack every gap, and loops until its counts are zero. It hands back the detailed PRD text, flow charts, user stories, the screen list, screens in words and the must-not list, made by code from one map file. Built for huge PRDs; the same method in one sitting for a small feature. On a PRD that already has the answers it verifies and does not redo. Adds to manuf-product-design (its step 3d); does not replace it. SKIP: a trivial change; a pack that is already locked and designed (manufacture assemble); cutting a process with no product to design (five-step). Triggers: "/product-walk", "walk the PRD", "walk it backward and forward", "box by box", "think this product through", "map the boxes", "is this PRD complete".
---

> **BOUND BY THE COMMUNICATION DOCTRINE — `~/.agents/communication-doctrine.md`.** Cite IDs, do not restate.

# /product-walk — think the product through, then design it

Source: worked out on Tvastra on 2026-11-23 and stated by Mohan that day. His words: "the idea is to do a comprehensive think-through of each element in the PRD", and "feed the needs, answer questions, tell the flow and the users and their context, and then it goes back and forth and has every answer".

## The answer

You feed it a product. It asks only what it cannot work out. It writes the product once, as one map file. Code finds every gap that follows from the map, including a subject of the eleven that no one answered, and makes every output from it. Readers judge what needs reading, and a second provider attacks every gap they report. It loops until eight counts are zero and three checks against the world pass. Then it recommends lock.

It writes drafts and questions. It cuts nothing, rules nothing and locks nothing. Only the owner does.

## When to call which

| You want | Call | What happens |
|---|---|---|
| A product or a PRD thought through, with nothing built yet | `/product-walk` | It asks what it needs, walks forward and backward, and hands back its outputs. It stops at the recommendation to lock. |
| The whole path from an idea to a pack someone can build | `/manufacture product-design` | It runs its own steps and calls this skill at its step 3d. Then the owner's lock, the screens in Claude Design, then the architecture. |
| A process cut down, with no product to design | `/five-step` | This skill calls it only when the product replaces work people already do. |

Nothing this skill does removes a step of `manuf-product-design`.

**Read `references/walk.md` before walking, and `references/map.md` before writing the map.** They hold the method. This file is the front door, the order and the back door.

## If the work is already there: verify, do not redo

| What is already there | What this skill does |
|---|---|
| A detailed PRD, never walked | It builds the map by quoting the PRD. Every answer it finds is written with the PRD's own words as its source. Nothing in the PRD is rewritten. Only the silences become drafts and questions. |
| A walk that is done, and a PRD that has not changed | It runs `walk-check.py`. On exit 0 it says so and stops. It walks nothing. |
| A walk, and a PRD that has changed since | Each round records which PRD it read. It walks only the boxes whose text changed, and the people whose flows pass through them. |
| A walk begun and stopped | It carries on. A brief already walked and attacked is kept. |

## The front door: what you feed it

Write `walk/intake.md` from what the owner gives, with one heading per row of this table. What the session drafts itself goes into the map with a draft id as its source. Ask for what is missing in a few piles by kind, each question with a recommendation. Inside a sitting, ask one at a time (principle B5).

| Fed in | What it is | If it is missing |
|---|---|---|
| The needs | What should change, for whom, and the one outcome number with its baseline and target. | Ask. The walk does not start without the outcome number. |
| The users and their context | Each role, where they work (site, store, desk, phone), and what is going on when they open the tool. | Ask for the roles. Draft the context and mark it as a draft. |
| The flow | The stages of the work in order, or what people do today. | Ask what people do today and where it is written down. Work done by hand with no tool is still a process. |
| The rulings | Everything the owner has already decided, each with an id. | Start with none. Every answer the owner gives from here on gets an id. |
| The must-nots | What the product must never do, and who must not see what. | Ask once. Add each one the walk finds. |
| The product-wide questions (ten questions and nine subjects) | What no box asks. The ten: the record of who did what, load, adoption, what is carried over, access without a login, offline, privacy, language, where the time goes today, and cost. The nine: the programme, readers, measures, feeders, the dossier, time, evidence, rules, exits. | Each is answered once, or written "not needed" with the reason (`references/walk.md` section 13). |
| The design rules | The standing UI rules, as what the PRD must say for each screen. | Given: `references/principles.md` part D. |

## The walk, in order

Each step is defined in `references/walk.md`. The section is beside it.

1. **Principles.** One principles file for the product, `walk/principles.md`, locked by the owner (`references/principles.md`). Until he locks it, its first line says it is a draft, and the walk goes on.
2. **Re-engineering first** (4.1). Where the product replaces work people already do, run the `five-step` skill on it: question every requirement, delete, simplify, speed up, automate, in that order. Only what survives is mapped.
3. **Write the map** (`references/map.md`): `walk/map.json`. The big boxes (4.2), the small boxes (4.3), the seven answers for every box, element and thing tracked (4.4), the step sheets (4.5), the master data (4.6), the must-nots and the product-wide questions. Each fact is written once, here. The eleven subjects are the programme, readers, measures, feeders, the dossier, time, evidence, rules and exits (answered in the map), and hand-offs and a checklist per person (made by code).
4. **Let code find what code can** (4.7, and the checks on each person's flow in 4.8): `python3 tools/walkmap.py check <spec>`. Fix the map, or write the gap as a question in `walk/QUESTIONS.md`.
5. **Make the outputs**: `python3 tools/walkmap.py build <spec>`. This makes the pivot of 4.8 and the whole back door. Never write or edit one of these files by hand.
6. **The readers** (3, 4.5, 5). At size: `python3 tools/walkrun.py briefs`, then `run`. Grok walks each stage and each person; Claude attacks. In one sitting: the session reads the outputs itself. It writes `walk/forward.md` (each answer and step sheet line it finds not held, and each failed word, against 4.4 and 4.5) and `walk/backward.md` (one sheet per person, against section 3).
7. **The second read** (6). Every "no", every failed word and every proposed cut is attacked by a different provider than the one that made it. A claim refuted with a quote is dropped. Every quote is matched against the text. In one sitting this is one call per round, with the outputs and the source inside the prompt; the other provider is asked in every round for a missing subject, against the eleven.
8. **Sort what stood** (7). Fixes the principles settle go into the map as drafts. The rest go to the owner as questions in piles, as proposed cuts, or as overrides.
9. **Count** (8): `python3 tools/walkrun.py collect <spec> round-N`. In one sitting, take the counts as `references/map.md` section 4 says and write `walk/counts.json`. Then `python3 ~/.claude/scripts/walk-check.py <spec>`.
10. **Loop** from step 3 on what changed. Stop when the check exits 0, or when everything left waits on the owner or on a real person. Then hand over.

## Done, and handed over

**Done** is `walk-check.py` exiting 0. That means all of these:

- the eight counts of `references/walk.md` section 8 are zero in the last round, none of the nine subjects answered in the map is open, and the two made by code (hand-offs, checklists) are built;
- the last two rounds added no claim that stood;
- no round used one provider for both reads;
- the outcome number has a metric, a unit, a baseline and a different target;
- every role's flow was confirmed by a named person who holds the role, or waived by the owner with a reason;
- every round recorded the size of the map, its adds and its cuts;
- the PRD has not changed since the last round read it.

**Handed over, not done** is the honest end when the session can go no further alone. Say which of these it is, and hand over the outputs with the piles:

- Only the owner's answers are missing. The questions, cuts and overrides are in their files.
- No second provider could be reached. Write `"attacker": "none"` in the round. A read by the same provider is a consistency check and is labelled as one (A28).
- No real person has confirmed a role. Write `{"role": "...", "pending": "<who is to be asked>"}`.

Never edit the counts to pass the check. The check reads what the walk reported; the second read and the owner are the guards on whether the report is honest.

## The back door: what it hands back

`walkmap.py build` makes every file below from the map. Shapes are in `references/outputs.md`.

| Output | What it is | File under `walk/` |
|---|---|---|
| The boxes | Every stage, box and element with its seven answers. | `boxes.md` |
| Flow charts | One for the whole product, one per stage, one per person. | `charts/` |
| The flows | Each person's flow, in order, with their home, their messages and their walkthrough. | `flows.md` |
| User stories | One per row of a person's flow, with the checks that show it is met. | `stories.md` |
| The screen list | Every screen, what it does, which boxes it serves, who uses it, and why it exists. | `screens.md` |
| Screens in words | For each screen: what it shows, what it says, what the person does, what happens next and what happens when it goes wrong. | the step sheets, in `boxes.md` |
| The master data list | Every rate, list, template and limit, with its keeper, its capture surface and key, its first load and its life. | `master-data.md` |
| A checklist per person | Per person, stage by stage: what they do and what they check. | `checklists.md` |
| Hand-offs | Per stage, the ordered hand-offs: who did it, who it goes to. | `handoffs.md` |
| Readers | Stage by role, so an empty cell shows; per reader, each measure with its definition. | `readers.md` |
| The must-not list | What the product will not do, why, who ruled it, and the box or screen that refuses. | `must-not.md` |
| The PRD text | Every answer with no PRD line behind it, as text the PRD must add. Drafts for the owner. | `prd-additions.md` |
| For the owner | Questions in piles, proposed cuts, and overrides. Written by the session. | `QUESTIONS.md`, `CUTS.md`, `OVERRIDES.md` |
| The counts | The file the check reads. | `counts.json` |

**Then the order is fixed: lock, then the design and the UI, then the architecture.** This skill stops at the recommendation to lock. `manuf-product-design` carries on from its step 3e.

## Scaling

The method is the same at every size. What changes is who reads.

- **A small feature:** one map, one session as the reader, one call to the other provider, in one sitting. A part with nothing to hold is one line of "not needed".
- **A huge PRD:** one map, cut into briefs by `walkrun.py`, many readers in parallel, resumable, with a pending file so another session can carry on (`references/walk.md` section 10).
- **Too big to walk whole:** map the big boxes and pivot the flows for the whole product, then take one slice at a time to zero, starting with one stage or state end to end. Write the stage ids of the slice in `slice` in the map: what lies outside it is not yet mapped and is not a gap, and the check says the walk is not done while a slice is set (`references/map.md` sections 3 and 5).

## Rules that do not bend

- Workers run with tools off. What a worker must read goes inside the prompt, never as a path.
- A prompt for Grok stays under 90,000 characters, preamble included. `walkrun.py` measures it.
- Two providers, Grok and Claude. Never the same provider on both reads (A28; A30 is in dotagents#49).
- Words only. No mock-up, schema or code for the product is made by this skill (principle B8).
- The list of needs is frozen for readers, never the owner. His live words after the lock are a dated revision, walked like any other.
- Nothing invented. A number, a name or a policy the owner has not given is a question, never map text (principle B7).

## Related

- `manuf-product-design` (the whole path; calls this at step 3d and locks at 3e) · `five-step` (step 2 here)
- `references/walk.md` (the method) · `references/map.md` (the map and the tools) · `references/outputs.md` · `references/principles.md` · `references/cases.md` (test cases, A21)
- `tools/walkmap.py` · `tools/walkrun.py` · `~/.claude/scripts/walk-check.py` · `~/.claude/hooks/manuf-pack-validate.sh` (runs the check on every pack)
