# The principles a product is designed and written by

Loaded by the `product-walk` skill, before the walk. Taken from a real product's
`specs/002-product-map/PRINCIPLES.md`, locked by the user on 2026-11-23.
The number in brackets is the a real product principle each line comes from.

## 1. The answer

Every product has one principles file, locked by the owner before the walk starts.
It has four parts. Part A is written new for each product. Parts B, C and D below apply to every product as they stand.
Every reader of the walk gets the principles at the top of its brief and cites them by number.
A feature inside a product uses that product's file. If the product has none yet, parts B to D apply as they stand, and part A is written from whatever the owner has ruled, even if that is three lines.

Two rules sit above the rest:

- **Every principle comes from something the owner ruled or wrote.** The source is beside it. A principle that is the map's reading of several rulings says so. Nothing in the file is new policy.
- **Principles outrank earlier rulings.** Where a ruling made before the lock breaks a principle, the principle decides. The map records the ruling that gave way, the principle that decided, and what the map now says. The earlier ruling's own record is never edited. Each case is listed for the owner, who can reverse any of them.
  A reader of the walk only proposes an override. The lead session first checks that the reader read the principle right. Where the ruling does break it, the principle decides.

A change after the lock needs the owner's word and a dated line in the file.

## 2. Part A: how this product works (written per product)

Write it from the owner's rulings, one line each, with the ruling's id beside it.
a real product's has fourteen. They are an example of the kind, and they bind a real product only.
These are the ones most likely to hold for another product. Put each to the owner as a draft. He confirms it or drops it.

| Candidate | From a real product |
|---|---|
| All the work happens in the tool. Side trackers, chat updates and email approvals go. | A1 |
| Each life stage is a box, and so is each decision or action inside it. A box names the elements it needs, master data included, who brings or keeps each, and the screen it is brought on. Then the work of the person in the box, on the screen where they use those elements. Then what comes out. For each person who touches it, the box says what they supply, what they act on and what they track, defined element by element: why, who, what, when, where, how and how much. The whole map, pivoted around one person, is the flow that is theirs. | A3; 2026-11-23 |
| The tool does what a tool can do. People decide and release. | A4 |
| Every gate has one owner, a time limit and a reminder. Lateness is put on whoever held the work. | A5 |
| No step without a reason. A step stays only when someone can say why. | A6 |
| One decider per decision. No named deputies, no added tie-breakers. | A7 |
| Where two parties could agree to hide something, the tool checks it against a second source. | A8 |
| Proof is taken at the source. Nothing is invented: a field or a number comes from its owner or is shown as not loaded. | A9 |
| A risk that is accepted or overruled is recorded with who accepted it. | A10 |
| Each person sees only what their role and scope allow. | A12 |
| What many roles do the same way is built once. | A13 |

## 3. Part B: how the PRD is written

| # | Principle |
|---|---|
| B1 | Why first, then what. The owner locks both before any screen design, schema or code. (B1) |
| B2 | Walk it from both ends. Forwards: stage by stage, box by box (inputs, steps, what comes out). Backwards: person by person, and for every box from the person in it and from each person who brings an element to it. (B2) |
| B3 | The PRD is complete when the two walks meet. Every need is served or cut by a ruling. Every flow answers a need. Every flow and screen reaches a PRD line. Every open point has a ruling. (B3) |
| B4 | Only the owner rules. His words carry a ruling id. The map's own choices carry a draft id and are never shown as his. (B4) |
| B5 | A question goes to the owner one at a time, with a recommendation. A question whose only answer is yes is not asked. (B5) |
| B6 | Existing before new. A view goes on a screen that exists. A flow used by many is built once. A record is named before any schema. (B6) |
| B7 | Nothing invented. A number, a field or a template the owner has not given is written as open, with who owes it. (B7) |
| B8 | Words only until the PRD is locked: no mock-ups, no schema, no code. (B8) |
| B9 | Plain words, by the Communication Doctrine. (B9) |
| B10 | Every count is computed and every claim is checked by a run. A review crosses providers. (B10) |
| B11 | Every state is a number in its place, by rules E1 and E1a. (B11) |
| B12 | Where an existing process is being replaced, run the five steps on it first, in order: question every requirement, delete, simplify, speed up, automate. Never automate a step that should not exist. (the `five-step` skill; 2026-11-23) |
| B13 | The order after the PRD is locked: the design and the UI, then the architecture. (2026-11-23) |
| B14 | A need is confirmed by a person who holds the role. Until then it is the owner's and the model's guess. The owner may waive a role, by name, with the reason. (pressure tests of 2026-11-23) |
| B15 | The product has one outcome number, with a baseline and a target. Every box serves it or supports a box that does. (pressure tests of 2026-11-23) |

## 4. Part C: how sessions share a large walk

For a walk run by more than one session or machine. A one-sitting walk needs only C1 and C7.

| # | Principle |
|---|---|
| C1 | A claim is attacked by a different provider than the one that made it. (C8) |
| C2 | One session owns the map and the tools. The others read, check and review, and write only the file a handoff names. (C1, C2) |
| C3 | The owner's rulings are kept apart from drafts in every file any session writes. (C6) |
| C4 | Nothing counts as read without an acknowledgement on the board. The sender checks for it before building on the handoff. (C7) |
| C5 | Work is split for wall-clock time. Whatever can run on another machine at the same moment is handed over, with the files it may write. (C10) |
| C6 | Quota decides where work runs. Read both meters before a run is started or handed over. (C11) |
| C7 | One pending file, kept current by whoever is working. When one session stops, another reads it and carries on. (C12) |

**What a session may do alone:** write words into the map as drafts. It cuts nothing and locks nothing.
**What only the owner does:** rule on a draft, a cut or a question. Lock the principles, the PRD and later each design.

## 5. Part D: design rules, as what the PRD must say

These are standing UI and UX rules; if your project keeps its own rules file, treat that file as their source.
The column here is what the PRD must say for each screen, in words, before any screen is drawn.

| Rule | What the PRD must say for each screen |
|---|---|
| U6 | Each field: who enters it and why the tool could not have known it. A field the tool could know is a defect. |
| U7 | The one question the person came with, answered on landing, with no navigation. |
| U8 | Which acts complete from the notification itself, writing the same record. |
| U4 | The posture: phone and seconds (approve, scan, glance), or desk and depth (tables, filters, bulk acts, exports). |
| U5 | Which flows work one-handed on a phone, for roles that work in the field. |
| U9 | What shows when there is nothing: never a sample number. |
| U10 | Loading, empty, error and offline, each named, for every screen that fetches. |
| U12 | What the first empty screen says it is for, and the first act it puts within reach. |
| U11 | The path each role is taken through on first sign-in. |
| U14 | For each report panel: its caption (view, period, date of data), so it can be shared as an image on its own. For each measure: its definition, what it is counted over, and its target or threshold with who keeps it. A threshold is master data. |
| U0, U1, U3 | The kit, chosen by audience before anything is designed. Nothing hand-rolled. Only the owner locks a design. |

## 6. House rules

A house rule settles one class of gaps for every screen and every step at once.
It is written when a round shows the same gap in many places, put to the owner once, and added to the top of every brief.
A reader then holds the check by quoting the rule's id.

a real product has eight. They are an example, and they bind a real product only:
a time ladder for every act with no ruled limit; what every number on a view shows; what every claim shows beside it; how any claim is returned; what a screen says after an act and when an act is not open; the four designed states of every screen; one tap for a main act; and the acts open to every role.

Each house rule names its source: the owner's ruling, or the principles it follows from.

A house rule binds readers and never the owner's live words. "The list of needs is frozen" is a house rule of this kind. It stops a reader adding a need. It never stops the owner. A need the owner states after the lock is a dated revision, walked like any other.
