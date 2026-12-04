# The two walks: checking a PRD from the person backwards and the step forwards

The method of the `product-walk` skill. `manuf-product-design` calls it at step 3d. Worked out on a real product on 2026-11-23 and locked there by the user
(`<project>/specs/002-product-map/PRINCIPLES.md`, sections E, F and G). Section 12 says what ran
there and what did not.

## 1. The answer

The walk exists so that every element in the PRD is thought through: why it is there, who brings it, who uses it, when, where, how and how much.
A PRD is ready for the owner's lock when eight counts are zero and two rounds running find nothing new.
That holds for a PRD written with this skill and for one that was adopted.
The counts cannot see a subject the map never raised. So the subjects are fixed, and each is answered or marked "not needed" with a reason (section 13).
A script checks it: `walk-check.py` reads the walk's one counts file and exits 0 or 1.
A PRD locked before this rule keeps its lock. There the walk's fixes are dated revisions under it, each ruled by the owner.
The counts come from two walks of the product in words.
The backward walk starts from each person and asks what they need to act, to verify and to report.
The forward walk maps every box and every element in it, then takes each step and writes what the screen shows, says and does.
Every gap a walk reports is attacked by a second provider before it counts.
The walk writes drafts and questions. It cuts nothing, rules nothing and locks nothing.

No screen is drawn while the walk runs. The step sheets are the design in words.

## 2. What a reader is given

A reader is a model with tools off. It gets one brief, inside the prompt, and nothing else (L1).

A brief is cut from the product's map (`references/map.md`). When this skill is called from `manuf-product-design`, the map is built from that skill's steps 3a to 3c. A brief holds only what the map says:

- **A role brief** (backward walk, cut after the chapter walks of that round are in): the actor, where they work, their flow as pivoted from the box maps (part 4.8), their jobs in their words, the flows those jobs name step by step, the screens those flows use, and the steps the actor owns.
- **A stage brief** (forward walk, read first): one stage or state as a big box, holding its small boxes: each decision or action, its person, and the elements it uses with who brings each and on which screen. Then its steps in order, each with its owner, trigger, what happens, when it is done, what happens if late, and its screen. Then what comes out. Then the screens.
- **At the top of both:** the product's locked principles and its house rules (`references/principles.md`).
- **Marked apart:** the owner's rulings carry their ruling id. The map's own choices carry a draft id. A reader may question a draft. It reports a ruling that breaks a principle; it does not overrule it.

A brief that a reader needs another file to understand is not finished.

## 3. The backward walk: one sheet per person

One sheet for every actor with a login, and for every outside party without one.
It is the last half of part 4.8. It is filled after parts 4.2 to 4.7 and after the pivot, with the person's pivoted flow beside it. The box maps come first, because a person's needs are checked against the boxes that name them.

1. **Who and when.** Where the person is when they open the tool (site, store, desk, phone). What just happened that made them open it.
2. **What they need.** Each need in their words, one line each: a thing to know or a thing to get done. Start from the jobs the map lists for them. Add a need only when a flow or a step shows the person must have it and no job states it.
3. **The three views.** Every need lands in at least one view. A need that spans two is listed once per view. Each view has fixed checks, and every check is answered.

| View | The question it answers | Fixed checks, one answer each |
|---|---|---|
| **Act** | What waits on me, and where do I do it? | trigger (what starts it) · screen (where it is done) · prefilled (what the tool already filled in) · time limit (the limit and the reminder) · next (what happens after, and who gets it) |
| **Verify** | Is what I was told true, and is the work right? | proof (the evidence beside the claim: photo, document version, second source) · claimant (who made the claim) · recourse (what the person can do if it is false: return, reject, reopen, escalate) |
| **Report** | Where does my work stand, and what do I tell the people above and beside me? | view (the screen that shows the number) · period and date (of the data) · drill-down (the way to the records behind it) · audience (who else sees the same number) · definition (what is counted) · over (what it is counted over) · threshold (the target or cut, and who keeps it) · bad (what bad looks like) |

4. **Trace each need.** Need, view, flow, screen, record, PRD line. A record is the stored thing a screen writes or reads: a claim, an order, a dated version of a rate. A link the map lacks is written as missing, never guessed. A need with no PRD line is listed as text the PRD must add. At size the generator traces from the map's own links, so a reader's answer does not carry the trace. In a one-sitting walk the session writes it on the sheet.
5. **Each check is answered yes, no or not needed, with a quote.** "Yes" needs the brief's own words, cut to under 25. "Not needed" needs the reason. A check with no quote is a "no".
6. **Every "no" carries a fix:** the exact words to add to the map, and the screen or step they belong on. A fix follows from the principles or from text in the brief. If it needs a number, a named person or a policy that neither gives, it is a question for the owner, with a recommendation.
7. **Extras.** Any flow, act or screen line for this person that no need uses, or that repeats another, with the reason it could be cut.

**Checks on the whole backward walk.** These are counted from the sheets or run by the generator. They are not judged by reading.

- Every role has all three views, or a ruling that it needs none.
- Every act has a verify beside it where someone else relies on the result.
- Every report number names the records it is counted from.
- Every need is traced to a PRD line, or listed as text the PRD must add.
- The counts of each are printed, and a second provider reviews the walk.

A need with no view, and a view with nothing in it, each go to the owner as one question with a recommendation.

**A reader who only watches gets a sheet like anyone else.** Someone not in the flow still has a first question they open the tool to answer, and the next few. Each is a need on their sheet, and each lands in the report view with all its checks, the four on the measure included. A measure with no definition, no denominator, or a threshold that nobody keeps is a "no". The measure checks come from a real product's second provider (gap 3), not from the user's words.
`readers.md` is the matrix of stage by role, made by code from the Track rows, so an empty cell shows. People with only Track rows are in it. Under it, each reader's measures are listed with their definition, what they are counted over, the bad level and who sets it.

When called from `manuf-product-design`, the backward walk checks that skill's actor catalogues (its step 3c). It does not replace them.
Verify is the view most often missing. Before a real product's walk it had been folded into the other two and never checked on its own.

## 4. The forward walk: boxes, elements, people, then steps

The idea is one thorough think-through of every element in the PRD.
The forward walk has eight parts. Do them in this order. No part needs a later one.

| Part | What it makes | File under `walk/` |
|---|---|---|
| 4.1 | The five steps on the process being replaced. Only when there is one. | `five-step/` |
| 4.2 | One big box map per stage or state. | the map; shown in `boxes.md` |
| 4.3 | One small box map per decision or action, with every element in it. | the map; shown in `boxes.md` |
| 4.4 | The seven answers, once, for every box, element and thing tracked. | the map; shown in `boxes.md` |
| 4.5 | One step sheet per screen, and the five-word test. | the map; shown in `boxes.md` |
| 4.6 | The master data list for the whole product. | the map; shown in `master-data.md` |
| 4.7 | The checks across the maps. | run by `walkmap.py check` |
| 4.8 | Each person's flow, pivoted from the map, with its checks. Then the backward walk of section 3 against it. | `flows.md` from `walkmap.py build`; its checks from `walkmap.py check`; then `backward.md` |

Parts 4.2 to 4.5 are done stage by stage. Parts 4.6 to 4.8 need every stage, so they come after all stages are in.

**Each fact is written in one place.** Parts 4.3, 4.6, 4.8 and 4.5 name things that part 4.4 or another part already holds. They point to it. They do not ask for it again.
Every line is answered yes, no or not needed, with a quote, as in section 3. Every "no" in these files counts in W2.

### 4.1 Re-engineering: the five steps, first

When the product replaces a process that already runs (trackers, messages, email approvals), run the `five-step` skill on that process before any box is mapped. Ask the owner once whether there is such a process and where it is written down. If it is written nowhere, the owner or a person who runs it describes it first. Its order is strict: question every requirement, delete, simplify, speed up, automate. Automating a step that should not exist is the failure it prevents.

- Question: every step and every requirement of the old process gets a named person who asked for it, and a why. This is the "why" of part 4.4, asked early.
- Delete: a step, an approval or a field with no named person and no why is a proposed cut. It goes to the cut list for the owner. The walk still cuts nothing itself.
- Simplify, then speed up: only on what survived. Merge steps, shorten hand-offs, drop duplicate checks, find the slowest loop.
- Automate last: what a tool can do, the tool does. People keep the decisions.

Only what survives is mapped into boxes. A product with no process before it skips this part.

### 4.2 The big box: one per stage or state

A big box is a whole stage or state. It is a row of small boxes.

| Line | What it answers |
|---|---|
| Who answers for it | The one person who answers for the stage closing. |
| The small boxes, in order | Each decision or action in the stage, with its person. This order is the order of work. |
| Why this stage | What goes wrong without it. It names the product's outcome number, or the stage it supports. A stage with no why is a proposed cut. |
| What comes in from outside | Each element that enters the stage from an earlier stage or an outside party, and the small box that uses it. Once it is an element of that box, part 4.4 says who brings it. |
| What goes out | Each result that leaves the stage, and the stage or person that gets it. |
| Starts and closes | What opens the stage, and what must be true for it to close. |
| Time | The start, the limit, the expected date and the actual date. Where each comes from, and who sets a plan or a target. A person must be able to see where things wait in this stage, and on whom. It is the `time` line of the stage in the map. |

The hand-offs inside the stage are not written again. They are the small boxes in order, each with a sender and a receiver. `handoffs.md` shows them per stage: who did it, who it goes to, and the box ids. A hand-off with no receiver is a gap that code counts.

Setting up master data before first use is a stage of its own, before the first stage of work.

### 4.3 The small box: one per decision or action

A small box is one person making one decision or taking one action. Elements come into it. The person in the box uses them. Something comes out.
A box's id is its stage and its place in the stage: `2.3` is the third box of stage 2. Each element and each tracked thing has the box id and a letter: `2.3a`.
An element is anything a decision or an action needs: a document, a number, a photo, a list, an earlier decision.
Master data is an element too: a rate, a price list, a template, a limit, a list of people or places. Someone fills it once and keeps it, and the tool uses it for a computation in the box.

The map is written from the side of the person in the box. It lists the box's elements under seven headings. The answers for each element are in part 4.4.

| Heading | What goes under it |
|---|---|
| Me, and what I decide or do | The person in the box, and the one decision or action the box is for. |
| What I bring | Each element this person fills in themselves. |
| What others bring me | Each element another person brings. |
| The master data I rely on | Each rate, list, template or limit a computation or a choice in this box uses. It is named here and defined in part 4.6. |
| What the tool works out | Each number or result the tool computes here, and the elements and master data it is computed from, so the person can open what is behind it. |
| What is carried in | Each element that came from an earlier box, and which one. Nobody is asked for these again. |
| What comes out | The result, who gets it, and which later box it becomes an element of. |

An element a person uploads (a photo, a document, a checklist) names three more things: who checks it, on which screen, and the screen where the whole set is seen with what is still owed. The first two say where it is looked at across days and across items. The third says where the full set is read. An upload with any of the three missing is a gap that code counts.

A box the tool does alone has no person and no screen. It still has its elements, what the tool works out, and what comes out.

### 4.4 Seven answers for the box, for every element, and for everything tracked

Why, who, what, when, where, how, how much. They are answered once, here.

- **Act** is the box itself: its one decision or action. These are the box's own seven answers, starting with why we need this step.
- **Supply** is answered once for each element that a person brings.
- **Track** is answered once for each thing a person watches in this box.

| Question | Supply (each element brought) | Act (the box's decision or action) | Track (each thing watched) |
|---|---|---|---|
| **Why** | The decision, action or computation in the box that needs this element, and why the tool could not already know it. | Why we need this step: what goes wrong without it. | What the person does with what they see: whom they chase, what they report, what they decide next. |
| **Who** | The one person who brings it. And who must not see it. | The one person who decides or does it. | Each person who watches it. And who must not see it. |
| **What** | The element. | The decision or action, and the elements used for it. | Where the box stands, who holds it now, what is late. |
| **When** | What tells them it is wanted, and by when, with the reminder. What the box shows while it is missing. | What opens the act, the time limit, and what happens when it passes. | When they are told: on each change, on lateness, or on a set day. |
| **Where** | The screen they bring it on, and whether that is a phone on site or a desk. | The screen they act on, and whether the act can be done from the message itself. | The view that shows it, and the way from there to the box. |
| **How** | What the tool already filled in, what they type, pick, scan or attach, and the proof that goes with it. | The name of the act, what they see beside it (who brought each element, when, the proof), what they can do if an element is wrong, and what happens next. | What the view shows, in what order, and what they can do from it. |
| **How much** | How much this is: the amount, the count or the size, in what unit, within what limit. | How much this is: the amount or count being decided. Up to what amount this person may decide, and who decides above it. | The number reported: how many or how much so far, counted from which records, for what period, and the level at which it turns late, over or short. These are the measure lines of the map: what is counted, what it is counted over, the target or threshold and who keeps it, and the way to the records. |

All seven are answered for every row. An answer is the map's own words, or "not needed" with the reason. A question left open is a "no".
Why comes first. A box, an element or a tracked number with no why is a proposed cut, whatever its other six answers say.
The why of a box names the product's outcome number, or the box it supports. A box that serves neither is a proposed cut.
How much has three meanings, and each is answered where it applies. One is how much this is: the amount of the thing itself. One is the reporting number: how many or how much, counted from the records, that someone watches or passes upward. One is how often: many times a day, daily, weekly, or a few times a year. A box that runs daily is walked before one that runs twice a year, and it gets the fewest taps.

**Every person who touches a box has a block in it, under the box's headings in `boxes.md`:** what they supply, what they act on, what they track. A person may have one kind, two, or all three. A kind they do not have is written in their block as "none" with the reason. "None" with no reason is a "no".
Someone who only tracks a box is still a person of that box: a manager who watches it, a requester who waits on it.

**Every element has two screens: the one it is brought on and the one it is used on.** The first is the Where of its Supply row. The second is the Where of the box's Act row. They can be the same screen when one person brings an element and uses it in one place.
Using the elements is the flow itself. So the use screen is the screen of the box's step, and part 4.5 checks that this screen shows every element.

### 4.5 One sheet per step, then the five-word test

One sheet for every small box that has a screen. Boxes that share a screen share one sheet: its lines cover each box's act.
The sheet is part of the map. Its nine lines are written there once, from the PRD, the rulings and the house rules. Lines 4, 8 and 9 (the words on the screen, the return of work, and what happens when it goes wrong) come most often from a house rule: quote the rule's id. A return of work is a small box of its own: the person who gets the work back decides what to answer.
A screen in the map that no box names is found by `walkmap.py check`. If no box needs it, it is a proposed cut.

**The nine lines.** Each is answered yes, no or not needed, with a quote, as in section 3. Lines 1, 2, 5 and 7 are checked against the box's Act row, not answered again: a line that disagrees with the row is a "no".

| # | Line | What it answers |
|---|---|---|
| 1 | Who and where | The person, and whether they are on a phone on site or at a desk. |
| 2 | What brought them | The task, message or date that opened this screen. |
| 3 | What it shows | What the tool already knows, laid out before the person does anything: every element of the box, each with who brought it, when, and its proof; the state; who holds it; the time left. An element of the box that the screen does not show is a "no". |
| 4 | What it says | The words on the screen: the one line at the top that answers their question, the name of each act, and the reason shown when an act is not open. "Yes" only if the brief gives the top line and the blocked reasons. |
| 5 | What they do | The one main act, and the few others. Each field they must fill, with why the tool could not know it. |
| 6 | Taps | The number of taps or entries from the message to the finished main act. |
| 7 | What happens next | Who gets it, what message they get and what it says, which clock starts. |
| 8 | The revision | When the work comes back: what the person sees (each point beside the part it is about), what they must answer, what is kept as it was, who reviews again and who does not, how many returns before it escalates. |
| 9 | When it goes wrong | Nothing to show, still loading, failed, no signal: what each says and what the person can still do. |

**Then the five-word test.** One yes or no per word, per step, with the line that fails it.

| Word | The question | Fails when |
|---|---|---|
| **Lean** | Is everything a person needs here, and nothing that no one needs? | Something needed is absent, or something is present that no need of any person uses. Both are listed: one to add, one to cut. |
| **Simple** | Does the screen answer one question and offer one main act? | The person has to choose where to look, or scroll past things that are not theirs. |
| **Elegant** | Does it work the way the same kind of thing works everywhere else in the product? | A review, a return, a handover or a proof works differently in two places. |
| **Efficient** | Is every tap, field, screen and wait on the way to the main act needed? | A tap that only confirms, opens or moves. The same thing entered twice. Work done that nobody uses. A wait with no reason. |
| **Thoughtful** | Did the tool do its part first, and does it tell the person what they would otherwise have to ask? | A field the tool could have filled. A block with no reason and no name. Work lost on a bad signal. No word on what happens next. |

A step is done when its sheet is filled and it passes all five.
The walk lists what to cut with the same weight as what to add.

### 4.6 The master data list: one for the whole product

It is built from the "master data I rely on" headings of every small box, not written from memory. Master data is the input most often missing, because no flow asks for it: it is set before the work starts.
Each piece of master data is defined once, here.

| Line | What it answers |
|---|---|
| What it is | The rate, list, template or limit, and what one row of it holds. |
| Who keeps it | The one person who sets it and changes it. The map is the one source for keepers. A keeper changed anywhere else after the lock is changed in the map first. |
| The key | What makes one row unique. |
| How it is captured | `form`, `upload` or `system:<name>`. Each kind of master data gets its own capture surface, with its key and columns. One screen for all of it is a "no": two entries kept on one screen each say why they share it (`shares_screen`). An upload names the columns a row holds. |
| The screen it is kept on | Where it is entered and changed. A sheet outside the tool is a "no". |
| The first load | Who loads it before the first real use, from what source, and how it is checked. This is a small box in the setup stage. |
| Versions | Each change is a new dated version. Work already done keeps the version it was computed with. |
| Its life | Six lines, each answered or "not needed" with the reason: how a change is approved, from when it applies, what happens to work in flight, how a wrong entry is corrected, expiry or renewal, and retirement. |
| Used by | Every box and computation that reads it. Master data nothing reads is a proposed cut. |
| When it is missing | What each of those boxes shows: that it is not loaded, and who owes it. Never a made-up number. |

To find what is missing, read every "what the tool works out" line and every "pick" in a How answer, in the order of the boxes. Each number the tool works out needs its rate or limit. Each field a person picks from needs its list. Each document the tool makes needs its template. Whatever has no entry in this list is a "no".
Keeping a piece of master data is a small box for its keeper, with its own seven answers. The map says which boxes keep which entries. A master entry with no box that keeps it, or whose keeping box belongs to someone other than its keeper, is now a gap that code counts. Who may save is the keeper's own box. On a real product the keepers named could not save, and no step kept master data current. The only exception is an entry that another system keeps: write `system:<name>` as its keeper. It then needs no person keeper, no box that keeps it, no life lines and no screen. It still needs its key, its capture, its first load and what a box shows when the feed is empty.
What feeds the boxes and is not in Settings has its own subject, `feeders` (section 13): people joining and leaving, assignment and reassignment, an approver away, a new site, unit or category, an outside party coming on or dropped, other systems, clocks and calendars, records carried over, and an upstream plan or budget. Each has someone who keeps it current, and a rule for when it is late, wrong or empty.

### 4.7 Checks across the maps

Each is counted from the files of parts 4.2 to 4.6. Each is a "no" where it fails.

- An element that is used in a box and brought by nobody. It is an element to add, with its Supply row.
- An element that is brought and used in no box. It is a proposed cut.
- An element with no screen to bring it on, or a box whose screen does not show it.
- An element two people bring. One person brings it.
- A person asked to bring what the tool could already know.
- A computation that uses a rate, a list or a limit that is not in the master data list.
- Master data with no keeper, no screen, no first load or no date.
- Master data with no key, no capture, or a life line left open.
- Master data that no box keeps, or that a box keeps for someone other than its keeper.
- A measure with no definition, no denominator, no threshold keeper, or no way to its records.
- A stage with no start, limit, expected date, actual or plan setter.
- A hand-off with no receiver.
- An uploaded element with no checker, no screen for checking, or no screen for the whole set.
- **The dossier check, per main entity.** List everything the model knows about it over its life. Each item is shown on its screen, one step away, or absent. History, issues, documents and legal and policy detail (`compliance`) are named homes. An entity may add homes of its own. Who may see what is written. An item absent is a "no". On a real product a Store screen existed and lacked risk, schedule, issues, payments, takeover, compliance detail and what comes after opening.

### 4.8 Pivot the whole map around each person, then walk backwards

The box maps are written box by box. A person does not live box by box. So, once parts 4.2 to 4.7 are done, collect every Supply, Act and Track row that names one person, across all boxes. Put them in the order of work: the order of the stages, then the order of the small boxes inside each stage. That list is the flow that is theirs.
The pivot is made from `boxes.md`. At size a generator makes it from the map file, the way a real product's `gen_briefs.py` cuts role briefs. In a one-sitting walk the session copies the rows and changes none of them. It is never written fresh beside the maps, so the two cannot disagree.

| The person's flow gives | What it is |
|---|---|
| Everything they have to do | Each row that names them, in order, with its box. The seven answers stay in part 4.4. |
| Their home | Three lists on landing: what I owe (Supply), what waits for me (Act), what I am watching (Track). Each row opens the box. The home shows exactly the pivot. |
| What tells them | For each row, the message that tells them it is theirs now. This is the When of that row. |
| Their walkthrough | The path they are taken through on first sign-in: their own flow, in order, and nothing else. |
| Before and after them | For each row, who they wait on and who waits on them, so they know whom to ask and who is held up. |

**Checks on each person's flow.** Each is a "no" where it fails.

- A break in the order: they must act on something, and nothing in their flow tells them it has arrived.
- A dead end: they supply something, and their flow never shows what became of it.
- Two rows that ask them for the same thing in two boxes.
- A person whose flow is empty, or only tracks, with no ruling that this is intended.

**The checklist per person.** It is made by code from the same pivot, never written by hand: for each person, stage by stage, what they do and what they check. It is `checklists.md`.

**Then the backward walk of section 3, one sheet per person, with their pivoted flow beside it.**

- Supply rows and Act rows land in the act view of their sheet. The five checks of the act view are answered from the row's When, Where and How.
- An Act row where the person relies on an element someone else brought also lands in the verify view: the proof, who brought it, and what they can do if it is wrong.
- Track rows land in the report view.
- A row in the pivot with no need on their sheet is a need nobody wrote down. A need on their sheet with no row in the pivot is a need no box serves. Both are a "no".

A person with no login, an outside party, still gets a sheet.
This is where the two walks meet. The forward walk says what each box holds. The backward walk says whether each person can bring what they owe, act on what they are given, and see what they must watch.

**How W2 is counted** is defined once, in `references/map.md` section 4: every gap code finds, plus each answer and each step sheet line the readers found not held.

## 5. The rules every reader is given

These go in every walk prompt, in these words or closer to the product's own.

- Use only the brief. A thing the brief does not hold is a "no". Do not fill it from general knowledge of such tools.
- "Yes" needs a quote from the brief, under 25 words. "Not needed" needs the reason.
- A check or a line that a house rule settles is held. Quote the rule's id. Do not ask for it again per screen.
- Quote names exactly as the brief writes them: flow names, screen names, step ids.
- For every "no", write the fix and where it goes. If the fix needs a number, a named person or a policy that the brief and the principles do not give, do not make one up. Mark it for the owner and write one question with a recommendation.
- Be strict both ways: what is needed and absent, and what is present that nobody needs.
- If a ruling in the brief breaks a locked principle, do not follow it silently. Report it with the ruling's id, the principle's id and what should change.
- Skip no job and no step. Answer every fixed check, no more and no fewer.
- The list of needs is frozen for readers. The freeze binds readers and never the owner's live words. A need the owner states after the lock is a dated revision, walked like any other. It is never declined because the list is frozen.
- Answer in the fixed shape and nothing else.

These are closed questions (L3). A reader asked "what is missing here?" always finds something, so the loop never ends.

**The three answer shapes.** A prompt is the task (section 3, 4 or 6), these rules, the principles, the shape, then the brief.

- *Role walk (the trace of section 3 is not in this answer; at size the generator adds the record and the PRD line from the map):* who and when; a list of needs, each with its job number, its view, the flows and screens it uses, and one entry per fixed check (check, held, quote, and on a "no": fix, where it goes, owner-only, question, recommendation); extras (what, where, why cut); overrides (ruling, principle, what changes).
- *Stage walk:* the big box map (six lines); one small box map per decision or action (its elements under seven headings); the seven answers for the box's act, for each element supplied and for each thing tracked; and the master data the chapter's boxes read (seven lines each). Each line with held, quote and the same fix fields. Then then a list of steps, each with nine lines (line, text, held, quote, and the same fix fields) and five words (word, pass, the line that fails it, fix fields); extras; overrides.
- *Attack:* how many claims were checked; refuted (claim number, quote, where it sits); invented (claim number, why); heavy (the fix, the worst that can happen); missed; missing subjects (the subject's key and the brief's own words that fail to answer it; each subject named counts once a round in W8).

Ship the walk prompt and the attack prompt with test cases (A21). `references/cases.md` holds three.

## 6. The second read

Every "no", every failed word and every proposed cut is a numbered claim.
Each claim is attacked by a different provider than the one that made it (A28).

The attacker gets the same brief and the numbered claims, and is told to prove the first reader wrong:

- A "no" is refuted by a quote from the brief that holds the thing, with where it sits.
- A failed word is refuted when the brief's text shows the step does not fail it.
- A proposed cut is refuted when a job, a flow or a step in the brief uses the thing.
- A claim the attacker cannot quote against stands.

**A claim refuted with a quote is dropped.** It stays in the round's file and leaves the counts.

**A quote that is not in the brief is not a quote.** Match every quote against the brief's text: the quote behind each "yes" of a walk, and the quote behind each refutation. A "yes" whose quote is not found becomes a "no". Before a claim is dropped, its refuting quote must be found. At size this is a string match in the collector, with spaces and case folded. A reader that could not read its brief can still write a quote.

The attacker also lists:

- **Invented fixes:** any fix that makes up a number, a named person or a policy. Such a fix goes to the owner as a question and never into the map.
- **Heavy fixes:** any fix heavier than the worst that can happen in the case it covers (section 7). Name the fix and the worst.
- **Missed:** up to five things clearly absent or wasteful that no claim covers. This is the side list that feeds count W7.
- **A missing subject, every round.** The attacker is given the eleven subjects of section 13. It lists one of the nine answered in the map only when the map's own answer does not answer it, with that answer's exact words as the quote. This is a closed question (L3): no quote, no listing, and an empty list is a good answer. The collector matches the quote against the brief, as it does a refutation, and drops a subject whose quote is not found. Each subject left counts once a round in W8, however many briefs name it, until it is answered in the map or the owner rules it not needed. A subject with no answer at all is already a gap code finds (W2). The two made by code are never listed. An attack that leaves the list out is not a second read. The list is not taken from a read in parts. This is asked in every round, not only in a round that found nothing.

Tell the attacker how often first readers are wrong. On a real product an earlier pass made false gaps in about one claim in four.

**Before a round is counted or applied, these must be zero:** briefs with no second read, briefs where one provider made both reads, answers with a job, a step or a check left out, and results read from a brief that has since changed. A left-out check is not answered. It is never read as held.

## 7. After a round

**Size every claim that stood first by the worst that can happen:** money lost, a record lost, work stuck, or nothing much. Only the first three earn a designed path: a flow, an approver, a screen. "Nothing much" gets "people settle it", or one line. Do not turn every gap into a flow. the user's case is a store being cancelled: "dont over complicate stuff on edge cases - look at what is the worst that can happen in edge cases like a store being cancelled". His answer for it was "we will communicate with the guy and cancel the purchase order give him another po and ask him to adjust the advance". On a real product the second provider called several proposed fixes too heavy.

Then every claim that stood goes to one of four places.

| The claim | Where it goes | Who acts |
|---|---|---|
| A fix that the principles or earlier rulings already settle | Into the map as a numbered **draft** | The skill writes it. The owner rules on drafts later. |
| A fix that needs the owner's number, person or policy | A **question**, in a pile with others of its kind (L7) | The owner |
| A proposed cut | The **cut list**, after the whole-model check below | The owner |
| A ruling that breaks a locked principle | The **override list** | A reader only proposes it. The lead session checks that the reader read the principle right. Where the ruling does break it, the principle decides. The owner can reverse any (L8). |

**Check every cut against the whole model first (L5).** A reader who saw part of a role will call things unused that are used elsewhere. Apply a cut only when the whole model agrees nothing uses the thing. On a real product the readers' cuts of home screens and reports were wrong, and none was cut.

**Settle a class with one house rule (L6).** When many "no"s are the same gap on different screens, write one rule that covers them, put it to the owner once, and add it to the top of every brief. The next round's readers hold the check by quoting the rule.

**A PRD line the owner later replaced.** Its answer's source becomes `ruling:<id>`, and the old quote leaves the quoted list, so the quote match of section 6 stops failing on it. On a real product a replaced rule kept failing until it was moved by hand. This comes from the lead session, not from the user's words.
**One source for keepers: the map.** A keeper changed anywhere else after the lock (on a real product, in `model.json`) is changed in the map first. Otherwise the master data table drifts from it.

**Regenerate the briefs, then walk again.** A round never starts on briefs older than the map.

## 8. Done, as counts

Each count is printed by a tool or counted from a file. None is judged by reading.
What each count is made of, and whether code or the readers count it, is defined once, in `references/map.md` section 4. The table below says what zero means.

| # | Count | Zero means |
|---|---|---|
| W1 | Needs not complete on act, verify or report, per role | Every person has what they need to act, to check and to report, or the owner has ruled it out. |
| W2 | Box lines, master data lines, person flow lines and step sheet lines not held | Every person who touches a box has what they supply, what they act on and what they track defined, element by element: why, who, what, when, where, how and how much. Every person's flow, pivoted from the boxes, has no break and no dead end, and matches their home. Every element of every box has a person who brings it, a screen it is brought on, and a screen where the person in the box uses it. Every piece of master data has a keeper, a screen, a first load and the boxes that read it, a key, a capture surface, a life, and a box that keeps it current. Every measure has its definition, what it is counted over, its threshold and keeper, and its records. Every stage has its time lines. Every hand-off has a receiver, every upload a checker and a place for the whole set, and every main entity a dossier. Every one of the product-wide questions is answered or marked "not needed" with a reason. Every step says what it shows, what it says, what happens next, how a return works and what happens when it goes wrong. |
| W3 | Fails of the five-word test | No screen and no step fails a word. |
| W4 | Extras not ruled on | Everything no one needs is cut, or kept with a reason. |
| W5 | Map drafts not ruled on | Every choice the map made is the owner's. |
| W6 | Answers with no PRD line behind them, and PRD requirements that reach no box | The PRD text carries the whole map, and the map carries the whole PRD. |
| W7 | Claims that stand this round and did not stand in the round before | Looking again finds nothing new. Zero in two rounds running is the dry rule. |
| W8 | What the attackers listed as missed, and the subjects they named with a quote as not answered, still open | Clean across providers. |

The eight counts see what the map holds. They cannot see a subject the map never raised. That is why the eleven subjects of section 13 are fixed, and an open one counts in W2.

**The loop.** One round: walk every brief, attack every claim, sort what stood (section 7), regenerate. Then walk what changed. Stop when W1 to W8 are zero and two rounds running added no claim that stood.

Then recommend lock. The owner locks. For a PRD that was already locked, recommend the start of design (step 4 of `manuf-product-design`).

**Three checks against the world.** The eight counts prove the map agrees with itself. They do not prove it is true, small or aimed at anything. These three do, and they are in the same file.

| Check | What it asks | Who answers |
|---|---|---|
| **The outcome number** | One number the product must move, with its baseline, its target and its unit. | The owner, at the front door. |
| **A real person per role** | Each role's pivoted flow (part 4.8) is read by a named person who holds that role. They answer one question: is this your job? What they say is missing becomes a need. The owner may waive a role, by name, with the reason. | The role holder, or the owner's waiver. |
| **Size, adds and cuts** | Each round records the size of the map (boxes, elements, screens) and how many things that round added and cut. A walk that cut nothing in any round says why. | The collector, or the session in a one-sitting walk. |

**The counts file.** Every walk writes `walk/counts.json` in the spec folder, and adds one entry after each round:

```json
{"outcome": {"metric": "days from request to approval", "baseline": 12, "target": 5, "unit": "days"},
 "roles": [{"role": "approver", "confirmed_by": "a named holder of the role", "date": "2026-11-20"},
           {"role": "auditor", "waived": "no auditor is in post yet; the owner stands in"}],
 "rounds": [
  {"round": 1, "walker": "second_provider", "attacker": "claude-sonnet", "new_claims_stood": 14,
   "W1": 3, "W2": 0, "W3": 1, "W4": 0, "W5": 0, "W6": 2, "W7": 0, "W8": 0,
   "size": {"boxes": 9, "elements": 31, "screens": 6}, "adds": 12, "cuts": 3}
]}
```

`python3 ~/.claude/skills/product-walk/tools/walk-check.py <spec folder>` exits 0 only when all of these hold:

- there are at least two rounds;
- the last two rounds each have `new_claims_stood` at 0;
- W1 to W8 of the last round are all 0;
- the outcome has a metric, a baseline, a target and a unit, and the target differs from the baseline;
- every role is confirmed by a named person with a date, or waived with a reason of at least 15 characters, and at least one role is listed;
- every round has its size, its adds and its cuts, and either some round cut something or the file gives `no_cuts_reason`;
- the PRD has not changed since the last round read it, when the round recorded which PRD it read;
- every round names a walker and an attacker, and they are different providers. Two Claude models are one provider, however they are written: `claude-sonnet`, `haiku`, `anthropic/opus`.

A missing count is not zero. It fails.
Two other shapes: `{"not_needed": "<the reason>"}` for a pack with no step a person takes, with a reason of at least 15 characters, and `{"see": "../NNN-product"}` for a slice pack whose walk ran once for the whole product.
A file holds one shape only. Rounds beside a `not_needed` or a `see` fail.
The check does not say which providers may be used. That is rule A30.
`manuf-pack-validate.sh` runs the check, so a pack cannot be handed to assemble with an unfinished walk. A spec created before 2026-11-24 without the file gets a warning and passes.
The script checks what a walk reported. It cannot tell whether the walk was honest, whether the named person really read their flow, or whether the outcome number is the right one. The second read, the owner and checklist item F73 of `manuf-product-design` are the guards for that.


These counts are the bar for step 3d. They are not the letter grades `manuf-design-qa` and `manuf-qa` give a pack.

a real product's section G numbers the same eight G1 to G8. They are W here because this skill already uses "G-guard" for something else.

## 9. Scaling

**A small feature gets the same sheets for its few roles and steps, by one reader and one attacker, in one sitting.**
The session writes the map itself, from the PRD and the flows, runs `walkmap.py`, and is the one reader of what comes out.
In each round, one call to the other provider attacks every "no", failed word and proposed cut of that round, with the outputs and the source text inside the prompt. In every round, the other provider is also asked for a missing subject against the eleven of section 13, not only in a round where the session found nothing. In a round where the session found nothing, it is sent the outputs and asked what was missed and which subject is missing. That is still a second read, and its provider is named in the round.
The session writes its verdicts in two files: `walk/forward.md` (each answer and each step sheet line it finds not held, and each failed word) and `walk/backward.md` (the person sheets of section 3). `walkmap.py counts` gives the gaps code found and the size of the map. The counts are taken from those, as `references/map.md` section 4 says, and written to `walk/counts.json`. Counting marked lines is not judging by reading.
Name both providers in the walk's file.
Two rounds running that find nothing new still apply. A first round that found anything is not one of them. Keep going until the last two rounds are both dry. That is at least three rounds when the first found anything, and it can be more.
No briefs, no runner, no pending file.
A part with nothing to hold is written "not needed" with the reason, in one line: no process before it (4.1), no computation and no choice list (4.6). One stage means one big box map.
If the other provider cannot be reached, the walk ends "handed over, not done". Write `"attacker": "none"` in the round, say in the hand-over that the second read did not happen, and do not run more rounds to look for dry ones. A read by the same provider is a consistency check (A28). It may be written down, labelled as that, and it refutes nothing.

**The full fan-out is for a product-sized PRD:** many roles, many stages or states, more text than one reader holds.
Then the map is a structured file, a generator cuts it into briefs, a runner walks and attacks them in parallel, and a collector prints the counts.
a real product had 21 roles with a login and 138 briefs in its second round.

**Too big to walk whole:** map the big boxes and pivot the flows for the whole product. Then take one slice at a time to zero. List the stage ids mapped in full in `slice` in the map (`map.md` section 3). Outside the slice, a stage with no box, time block or why, a PRD requirement that reaches no box, master data that no box reads or keeps, and a must-not refused at an id not in the map are not gaps. `check` prints how many checks the slice left out, and the walk is not done while a slice is set.

Between the two, grow by need. The first thing to add is the brief, when the reader can no longer hold the PRD and the flows at once.

## 10. Running it at size

**The runner is in `tools/`, and `references/map.md` says how to use it.** `walkmap.py` reads one map file, finds every gap that follows from the map alone, and makes every output. `walkrun.py` cuts the map into briefs, has one provider walk and Claude attack, matches every quote, and writes the counts. a real product's own five tools (`a real product/tools/`) are where the method first ran, on that product's own map format.

**Before any prompt is sent:** the brief's text is inside it, its length is measured, and a prompt over the cap is split or sent to Claude whole. The prompt tells the reader to call no tool, because everything it needs is in the prompt. A result made from a cut prompt is not a read. Throw it away and read again.

**Files, all under `walk/` in the product's spec folder** (a real product's own run kept them under `pass/` and predates the counts file):

| File | Holds |
|---|---|
| `briefs/` | One file per role part and per chapter, generated, never hand-edited |
| `map.json` | The whole product, written once (`references/map.md`). Every output is made from it. |
| `boxes.md`, `flows.md`, `stories.md`, `screens.md`, `master-data.md`, `checklists.md`, `handoffs.md`, `readers.md`, `must-not.md`, `prd-additions.md`, `charts/` | The outputs, made by `walkmap.py build`. Never edited by hand. |
| `backward.md` | The person sheets of section 3, in a one-sitting walk. At size they are in the round results. |
| `counts.json` | One entry per round, written by the collector: both providers, the eight counts, the new claims that stood. `walk-check.py` reads it (section 8). |
| `round-N/` | One result per brief: the walk, the numbered claims, each verdict, both providers' names, the hash of the brief that was read |
| `QUESTIONS.md` | The piles for the owner, by kind |
| `CUTS.md` | Proposed cuts that passed the whole-model check |
| `OVERRIDES.md` | Rulings against principles: what changed, what stands, and why |
| `PENDING.md` | What is running and where, the next steps in order with their commands, what waits on the owner, the last quota readings (L11) |

**Cutting a big role (L4).** Cut it by whole jobs, and keep together the jobs that name the same flows, so one long flow is read once. Each part holds some jobs whole, with every flow and screen they name, and only the owned steps done on its screens. Each part lists the other parts' wants, so the reader does not add them again.

**How a walk is merged.** It is not merged check by check. Each job and each step sits in exactly one part, so the parts' answers are joined. A single job or step still too long for the second provider goes to Claude whole, and the second provider attacks it in parts.

**How an attack is merged.** An attack splits cleanly. A claim is refuted if any part holds the quote. A fix is invented only if no part gives its number, person or policy. The missed list is not taken from a read in parts.

**Providers (L9).** Claude and one other provider only. The other provider walks first because it has the room, and Claude attacks. When Claude walks, the other provider attacks. A result where one provider made both reads is thrown away.

**The 90,000 cap (L2).** A prompt for the second provider, with its preamble, stays under 90,000 characters. Its CLI cuts the middle out of a longer prompt and tells the model to go and read a file. With tools off the model then stops, or answers from the cut text, and nothing in the answer says so. Size the briefs so a part plus the task fits. a real product's generator capped a part at 60,000.

**Quota (L10).** Before a run starts or is handed over, check how much quota is left on each provider (for Claude, the usage meter: window used, its reset, week used). Put Claude-spending work where more of the window is left. Worker reads go to the second provider first.

**Resume.** A brief already walked and attacked across providers is skipped, so a stopped run carries on where it stopped. A brief whose answer left out a job or a step is walked again.

**A cap on the owner's pile.** Ask the owner once how many questions they will rule in one sitting. Do not start the next round while more than that number wait on them. A round started on a full pile only makes the pile longer.

**No tooling changes mid-round (L12)** unless a run is broken.

## 11. The twelve lessons

Each cost real time on a real product on 2026-11-23.

| # | Lesson | What it cost |
|---|---|---|
| L1 | Workers run with tools off. What a worker must read goes inside the prompt, never as a path. | A worker given a path answers from nothing and does not say so. |
| L2 | The second provider never gets a prompt over 90,000 characters. Split into parts. | Six attacks were made from briefs its CLI had cut silently. Probed: whole at 98,491 characters, cut at 108,344. |
| L3 | Ask closed questions. | Open-ended readers never come back dry, so the loop never ends. |
| L4 | Cut a big role by job, and group jobs that name the same flows. | One role repeated 65,000 characters of steps in every part. |
| L5 | Check every cut against the whole model before it is applied. | Readers of one part called home screens and reports unused. The whole model showed each was reachable. |
| L6 | Settle a class of gaps with one house rule, not item by item. | One time ladder settled 146 time-limit questions. |
| L7 | Questions go to the owner in a few piles by kind, each with a recommendation. Only the owner rules. | Round 1 left 634 standing claims. They went to the owner as piles, one per kind of check. |
| L8 | Where an earlier ruling breaks a locked principle, the principle decides, and the override is recorded for the owner to reverse. | Readers proposed 74 overrides on 30 rulings. Judged one by one: 3 changed, 3 pairs disagreed with each other, 5 went to the owner, 19 stood because the reader had misread the principle. |
| L9 | Two providers only, Claude and one other. The other first. Never the same provider on both reads. | One provider ran out of quota mid-run, and two unkeyed ones each cost a failed attempt. |
| L10 | Read both quota meters before starting or handing over a run. | One machine reached 82% of its 5-hour window mid-round and had to stop. |
| L11 | One pending file, kept current, that any session can continue from. | Two sessions started the same round. One run was thrown away. |
| L12 | No tooling changes mid-round unless a run is broken. | Two experiments were queued mid-round. The owner cancelled both: "stop experimenting, finish the job". |

L8 has a second half. A reader's override is a claim, not a ruling. Most were misreadings.

## 12. What ran on a real product, and what did not

Read on 2026-11-23, while round 2 was still running.

- **Ran:** role briefs cut by whole jobs. one provider walks with Claude Sonnet attacking, and the reverse as fallback. Attacks in parts. The checks of section 6 before a round is applied. Round 1 ended with W1 to W4 at 321, 85, 75 and 153.
- **Not yet reached:** zero on any count, or a dry round. The stopping rule is locked and untested to its end.
- **On a real product's own tools, which are not this skill's:** W1 to W4, and the missed list behind W7. W5 and W6 are printed by a real product's map generators. Those were not read when this file was written. W8 has no tool.
- **Carried from the principles and from the user's words of 2026-11-23, not from the tools:** the box maps of section 4, at both sizes and from the person's side ("each person fills a box with some elements, and may use some elements brought by other people, or may just use elements in the box for a decision or action; we need to map all the screens and inputs that need to be brought into the box and used by the person in the box"; "both screens have to be there for each player"; "used by is the flow itself"; box size: "both levels", "from the person perspective"; "they need to fill the box with master data, for example, which is going to be used for some computation in the box"; "what the person needs to supply and what he needs to act on and what he needs to track in each box should be clear, and how"; "you can then use the whole map and then pivot it around a user and what all they have to do, and help them with the flow that is theirs"; "who, what, when, where, how, how much are all to be defined", "for each element", "also why"; "why do we need this step, and how much is kind of reporting, or how much is this"; "the idea is to do comprehensive think through of each element in prd"; "also use Elon Musk's 5 step process, for reengineering"). a real product's principles state the box (each chapter names what it needs, who supplies each input and the screen that asks for it), and its chapter briefs carry the inputs. Its walk prompt of 2026-11-23 asked for the nine lines per step and did not ask for a box sheet.
- **Added after two pressure tests on 2026-11-23 (one by the author, one by another model), not run anywhere yet:** the three checks against the world in section 8, "how often" and "who must not see" in the seven answers, the cap on the owner's pile, and matching every "yes" quote. The tests agreed that the eight counts prove the map agrees with itself and nothing more.
- **Dropped:** the "served" summary of a real product's role prompt. It fed no count.
- **Added here, not run on a real product:** matching each refuting quote against the brief before a claim is dropped (section 6). The counts file and `walk-check.py` (section 8): a real product's collector prints its counts, and nothing there reads them back as a gate. Locking a PRD written with this skill after the walk.
- **Drafted and never run:** a per-check merge for a walk in parts (yes if any part quotes it, not needed only if every part says so, otherwise no). It was cancelled before its test. Do not use it without testing it against a whole-brief walk.
- **Counts in a one-sitting walk are counted from the sheets' marked rows.** PRINCIPLES section G says a tool prints each count. For a small feature this file lets the session count them, and at size it keeps the tool.
- **The step sheet has eight lines in PRINCIPLES section F and nine in the tools.** The tools count taps as its own line. This file follows the tools.

**Found on a real product after the lock, 2026-11-24.** The walk passed all eight counts. the user locked the PRD. The screens were then drawn, and he found these the same day. Each is closed above.

1. The walk covered the flow, not the programme: the whole set of stores had no subject (`programme`).
2. People who only watch were not walked as readers: the first question and the next few were never asked (`readers`, `readers.md`).
3. Reports had captions but no definition, denominator, target or keeper (the measure lines). From the second provider, not from the user's words.
4. Master data was walked to its first load only: no box kept it current, the keepers named could not save, and nothing covered expiry or renewal (the life lines, `keeps`).
5. No capture screen existed for uploading master data: one screen held 54 entries (key and capture).
6. No one place held everything about a main thing (`dossier`, `entities`).
7. Time was not walked: no planned date, expected date, timeline or bottleneck (`time`, the stage time lines).
8. Hand-offs inside a stage were not visible (`handoffs.md`).
9. Uploaded evidence had no place where it is checked, and no place where the whole set is seen (`evidence`, the upload checks).
10. There was no checklist per person (`checklists.md`).
11. Edge cases were over-built: every gap became a flow, an approver and a screen (section 7, size by the worst that can happen).
12. "The list of needs is frozen" was used against the owner (section 5).
13. The counts could not see any of this, and the attacker was asked for what was missed only in a round that found nothing (the subjects, section 6).
14. Small tool points: a replaced PRD line kept failing the quote match, and keepers changed in another file did not reach the map (section 7). From the lead session, not from the user's words.

Not known: all 14 come from one large product. Whether a small one-sitting walk has them is not known. None of the new checks has run on a real product map.

**Tested on an IT asset tracker, 2026-11-25.** A second product, an IT asset management tool, built and live. One reader mapped one stage of it (9 boxes, 22 elements, 6 people) and ran `walkmap.py check`: 179 gaps, about 70 of them true. The rest were false alarms caused by the shape of the skill. What it showed:

- Two subjects were missing. Rules (`rules`): the product's replacement rule read the wrong value at the moment it was locked, and a request could not be raised on a person's behalf. Exits (`exits`): cancelled and expired requests, and assets that went missing, were states the normal close did not cover.
- The words of the subjects carried the first product: store opening, cities, life stages, photos of people. They are now neutral. `record`, `carry_over` and `privacy` ask a little more, and `feeders` asks what happens when a feed is late, wrong or empty.
- False alarms, now fixed in the tool: a system named as keeper was refused for want of a person; a measure that is only described was asked for the keeper of a threshold; boxes on one screen were each asked for a sheet; the part of the product not yet mapped was counted as gaps (now `slice`). Outputs also printed "None", empty headings, a stage id as receiver and a raw master data id.

Not known: both products are record-and-workflow tools run by a small staff. No reader and no second provider ran on that product: only the code check did. Only one stage was mapped. Whether eleven subjects are enough for a different kind of product is not known.

## 13. The product-wide questions, and doubts settled

**The product-wide questions.** No box asks these, and a product fails on them. Each is answered once for the whole product, in the map, or written "not needed" with the reason. An open one counts in W2. There are ten questions and nine subjects, and all nineteen keys sit in one map object.

The ten questions:

| Key | The question |
|---|---|
| `record` | Is who did what and when kept, for every act a must-not or a dispute could turn on? And how does the tool learn that its record disagrees with the world (a count, a scan, a dispute), who may say so, and how is it corrected without erasing what was recorded? |
| `load` | How many of each thing at once, and how long may the slowest act take? |
| `adoption` | Why would each person use it, and what do they do today that it replaces? |
| `carry_over` | What exists today (records, work in progress), and how does it get in, on what day does the product switch over, and what is the way back? |
| `access` | How is a person with no login let in, and what stops a link reaching the wrong person? |
| `offline` | What happens to work done with no signal, and to two edits of the same thing? |
| `privacy` | Which elements hold personal data, including images of people, who may see them, and how long are they kept? |
| `language` | What language and reading level does each kind of user have? |
| `waiting` | Where does the time go today: in the steps, or in the waiting between them? |
| `cost` | What does it cost to build and run, against what the outcome number is worth? |

**The eleven subjects.** Nine are answered in the map, by key. Two are made by code and need no answer. Together they are the fixed list the walk cannot skip, and the attacker is asked for a missing one in every round (section 6).

| Key | The subject |
|---|---|
| `programme` | The whole set of the main thing (a programme, a fleet, a portfolio) as a subject of its own: how many in each state or stage, what is late or stuck against plan, what is held and what is free, the cost in total and per unit, what each person and each outside party can take on, the time a thing takes end to end, and the list of what could go wrong. |
| `readers` | For every reader, in the flow or only watching: the first question they open the tool to answer, and the next few. |
| `measures` | Every measure a person watches has a definition, what it is counted over, a target or threshold with its keeper, and a way to the records behind it. |
| `feeders` | What feeds the boxes and is not in Settings: people joining and leaving, assignment and reassignment, an approver away, a new site, unit or category, an outside party coming on or dropped, other systems, clocks and calendars, records carried over, an upstream plan or budget. For each: who keeps it current, and what happens when it is late, wrong or empty. |
| `dossier` | For each main entity, one place that holds everything the model knows about it over its life. |
| `time` | Every stage, and every dated obligation on a thing (return by, expiry, renewal), has a start, a limit, an expected date and an actual. Where each comes from, who sets a plan or target, and how a person sees where things wait, and on whom. |
| `evidence` | For every upload: who checks it, where, across what, and where the complete set is seen with what is owed. |
| `rules` | Who may do what, and by which rule: each rule a decision or a refusal rests on, which rule wins when two meet, who may override it and how that is recorded, and which two acts one person may not both do. A person can see the rule that produced a decision about them. |
| `exits` | Every way a main thing leaves besides the normal close: cancelled, expired, lost, rejected, written off, handed back. For each: who may say so, what state it ends in, and what happens to work and money in flight. |
| (code) `handoffs.md` | The hand-offs inside each stage, each with a sender and a receiver. |
| (code) `checklists.md` | A checklist per person: what they do and what they check, stage by stage. |

**Doubts settled.** Two readers followed this method on real cases on 2026-11-23 and stopped at these points. Each is decided here.

| The doubt | The rule |
|---|---|
| Where the product's principles file lives | `walk/principles.md`. Until the owner locks it, it is a draft and says so on its first line. |
| What a quote is when there is no brief | In a one-sitting walk the source is the PRD line, the intake line or the ruling. An id counts as the source when the line it names holds the words. At size, the quote is the brief's own words. |
| "An answer in the map's words" against "yes, no, with a quote" | The map holds each answer with its source. Yes, no and not needed are a reader's verdict on that answer. They are two things, written in two places. |
| Whether the session may fill an open answer itself | Only where the principles, a house rule or the intake settle it. That is a draft, with a draft id. A number, a person or a policy stays open and goes to the owner. It counts as a "no" until he rules. |
| So the counts cannot reach zero without the owner | Correct. When only the owner's items and real people's confirmations are left, stop and hand over. Do not keep walking. |
| What counts as one in W2 | One for each answer that is open or not held: a cell, not a row. Plus one for each gap code finds. |
| Piles, or one question at a time | Questions are written in piles by kind. In a sitting with the owner they are asked one at a time, the pile's recommendation first. |
| Whether there is a process to re-engineer | Work people do today by hand counts, even with no tool and nothing written. Ask the owner or a person who does it to describe it, then run the five steps. |
| Whether master data needs a setup stage | Only when this product keeps it. Where another system already keeps it, name that system as the keeper and write no setup stage. |
| A walkthrough for a person with no login | Their first open of the link they are sent. |
| Where the results of the cross-checks go | Nowhere by hand. `walkmap.py check` prints them and `counts` counts them. |
| A sheet per box, or per screen | Per screen. Boxes that share a screen share its sheet. |
| A design rule with no line of its own | The first empty screen is line 9. A report panel's caption is the How much of the thing tracked: its period, its date and the records it is counted from. What the number means is the `measure` of that thing: what it counts, what it is counted over, its target or threshold with its keeper, and the way to the records. |
