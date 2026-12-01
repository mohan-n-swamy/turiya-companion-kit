# What the walk hands back, and the shape of each

Loaded by the `product-walk` skill when it builds its outputs. Every output is made from `walk/map.json` by `tools/walkmap.py build`.

## 1. The answer

The outputs are listed in the back door table of `SKILL.md`. `tools/walkmap.py build` makes each one from `walk/map.json`, row for row. None adds a fact the map does not hold.
If an output needs something the map lacks, that is a gap in the map. Fix the map and build again. Never edit an output: `walkmap.py build --check` fails when one was edited by hand.
The master data list is defined in `walk.md` part 4.6, and the counts file in `walk.md` section 8.
`master-data.md` also shows, per entry, its capture surface (form, upload with its columns, or system), its key, who keeps it and its life: approval, from when it applies, work in flight, correction, renewal and retirement.

Every output carries the box ids of `walk.md` part 4.3 (`2.3`, and `2.3a` for a row), so a line in any output can be followed back to its box.

## 2. Flow charts

Three kinds, all written as Mermaid text in `walk/charts/`, so they can be read, compared and made again.

| Chart | File | What it shows | Made from |
|---|---|---|---|
| The whole product | `product.md` | Each stage or state as one node, in order, with what passes between stages. | The big box maps (4.2). |
| One per stage | `stage-<n>.md` | Each small box as a node, with its person. An arrow for each result that becomes an element of a later box. Elements that come in from outside enter from the left. | The small box maps (4.3) and their "what comes out" lines. |
| One per person | `person-<role>.md` | That person's flow in order: what they supply, what they act on, what they track. Who they wait on and who waits on them at each point. | The pivot (4.8). |

Rules for every chart:

- A node is a box. Its label is the box id, the person, and the decision or action in a few words.
- An arrow is a result or an element moving. Its label is the element's name.
- A decision that can go two ways has both arrows, each labelled with the answer. The "no" path and the return of work are drawn, not left out.
- A box the tool does alone is drawn with a different shape and no person.
- Nothing is on a chart that is not in the maps. A box with no arrow in or no arrow out is a gap: nothing starts it, or nothing uses its result.

Shape of a stage chart:

```mermaid
flowchart LR
  in1[/"quote from supplier"/] --> b21
  b21["2.1 Requester: raise the request"] -->|request| b22
  b22{"2.2 Approver: approve the cost"} -->|approved| b23
  b22 -->|returned with reason| b21
  b23(["2.3 Tool: issue the order number"]) -->|order| out1[/"to stage 3"/]
```

A styled picture, if one is wanted, is made after the lock through the rig's diagram skills. The Mermaid text is the source.

## 3. The flows

`walk/flows.md`. One section per person, made by the pivot (4.8). In this order:

1. Their rows, in the order of work, each with its box id.
2. Their home: what I owe, what waits for me, what I am watching.
3. What tells them, per row.
4. Their walkthrough on first sign-in.
5. Who they wait on and who waits on them.

## 4. User stories

`walk/stories.md`. One story per row of a person's flow. A story adds no fact. It is the row's seven answers in one sentence, and the checks that show it is met.

Shape:

```
2.2a  Approver  (act, weekly)
As the approver, when a request over my limit reaches me, I approve or return its cost
on the approval screen, so that the order is not placed on a wrong price.
Met when:
- the screen shows the cost, the quote behind it, who raised it and when        (4.5 line 3)
- I can approve in one tap, or return it with a reason                          (4.4 How)
- above my limit the act is not open, and the screen says who decides           (4.4 How much)
- with no signal, the screen says the decision is not open                      (4.5 line 9)
- after I act, the screen says who has it now and by when                       (4.4 How)
```

- The sentence is: as *who*, when *when*, I *what* on *where*, so that *why*.
- "Met when" has one line per answer that can be checked, each with where it came from. How and how much give most of them. Line 9 of the step sheet gives what happens when it goes wrong.
- A story with no "so that" has no why. That row is a proposed cut.
- Stories are grouped by person, in the order of their flow, so a person's stories read as their job.

## 5. The screen list

`walk/screens.md`. One row per screen, made from every Where answer in part 4.4 and every step sheet.

| Column | What it holds |
|---|---|
| Screen | Its name, the same everywhere it appears. |
| Why it exists | The boxes it serves, by id. A screen that serves no box is a proposed cut. |
| Who uses it | Each person, and whether they are on a phone on site or at a desk. |
| What it does | Each act on it, and each element brought on it. |
| What it shows | Each element used on it. |
| How often | From the boxes it serves: the most frequent one decides. |
| Who must not see it | From the Who answers. |

Two more kinds of screen are named in the map and checked by code. Neither is a row of this list.

- **A capture surface per kind of master data** (gap 5). Each master entry names how it is captured: a form, or an upload whose columns are `row_holds`, or the system that feeds it. The entry's key goes with it. Where another system keeps the entry, its keeper is `system:<name>` and the list prints the system's name. `master-data.md` shows both. One screen that holds many entries is not a capture surface for each.
- **A dossier screen per main entity** (gap 6). Each entity in `entities[]` names one screen, which must be in the screen list, and four homes (history, issues, documents, and legal and policy detail, whose key is `compliance`) and who may see what. Each home takes "not needed" with a reason. An entity may list more homes under its own keys. A main entity with no screen or no home is a gap. `screens.md` ends with one dossier section per entity: its one place, every home the entity lists, and who may see what.

Two checks, both counted:

- Two screens that do the same thing for the same person are one screen. List the pair as a proposed cut.
- A box whose Where names a screen that is not in this list, or a screen in this list that no box names.

## 6. Screens in words

The step sheets are this output: the nine lines of part 4.5 for each screen, with the five-word test. They are written once, in the map, and appear in the stories and in `boxes.md`. Boxes that share a screen share one sheet.
A designer reads it in place of a wireframe: what the screen shows, what it says, what the person does, what happens next, what happens when the work comes back, and what happens when it goes wrong.
It holds no layout. Layout is the designer's, after the lock, inside the kit.

## 7. The must-not list

`walk/must-not.md`. One row per thing the product will not do.

| Column | What it holds |
|---|---|
| The must-not | What the product never does, in one sentence. |
| Why | The harm it prevents. |
| Who ruled it | The owner's ruling id, or the principle it follows from. A must-not from neither is a draft for the owner. |
| Where it is refused | The box and the screen that refuse it, and what the screen says when it does. |
| Who must not see what | For a must-not about seeing: the element, and each role that must not see it. |

It is filled from four places: what the owner said at the front door, the product's principles, every "who must not see" answer in part 4.4, and every act a step sheet says is not open.

Then every box is read against the list. A box that does a must-not is a "no". A must-not with no box or screen that refuses it is a "no": it is a rule that nothing enforces.

## 8. The PRD text

`walk/prd-additions.md`. Every answer in the map whose source is a draft, or that names no source, grouped by stage, each line with its box id, the question it answers and its draft id. Answers that came from the PRD or from a ruling are not listed: the PRD already carries them.
The owner's PRD is not rewritten by this skill. The additions are drafts. The owner rules on them, and what he accepts goes into the PRD under its revision table.

## 9. For the owner

`walk/QUESTIONS.md`, `walk/CUTS.md` and `walk/OVERRIDES.md`, written by the session, as in `walk.md` section 7. Each line has a number, the box it is about, the question or the proposed cut, and the recommendation. Questions are in piles by kind, each with a recommendation. Cuts are listed after the whole-model check. Each override names the ruling, the principle and what would change.

## 10. A checklist per person (gap 10)

`walk/checklists.md`. Made by code from the map. One section per person, stage by stage, in the order of work. Under each stage two lists: what the person does (their boxes, each with its box id and act) and what they check (the things they track and the uploads they check, each with its box id, the screen where it is checked and the screen where the whole set shows). A person with no row in a stage has no line for it, and a heading is never printed with nothing under it. The checks also list, for each box the person acts in, every element another person brought or that was carried in ("check <element> brought by <who>"), because a person who approves on someone else's input has something to verify. A person who only watches has the checks only.

## 11. Hand-offs inside a stage (gap 8)

`walk/handoffs.md`. Made by code from the `out` of each box. One section per stage, the hand-offs in order. Each line: the box and person that did it, what passed, the person it goes to, and the box id where the hand-off names a box. A receiver that is a stage shows the stage's name. A stage that holds no box has no table. The last column marks a row where the person changes (the real hand-off) apart from a row where the same person, or the tool, carries on, and a row that leaves the stage. A hand-off with no receiver shows as NOBODY and is also a gap in the map.

## 12. The readers (gaps 2 and 3)

`walk/readers.md`. Made by code from the track rows.

1. A matrix of stage by role. Each cell holds the tracks that role has in that stage, by id. An empty cell shows. People with `only_tracks` are in it.
2. Per reader, each measure they watch: what it counts, what it is counted over, when it is bad, who sets that, and the way to the records.

A reader with no tracked row shows as "watches nothing". A setter that is a master entry shows the entry's name, not its id. A measure with no threshold shows "not needed" and its reason. The matrix counts track rows only: a person who reads a screen while acting is in `checklists.md`, not here.

## 13. The grid of roles by things (C-1)

`walk/grid.md`. Made by code from the map: one table, roles down the side, entities across the top, each cell the letters (C R U D) the boxes give that role for that entity, marked where it differs from what the entity's `roles` says. A blank cell means the role has nothing to do with the thing.
