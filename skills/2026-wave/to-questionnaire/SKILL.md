---
name: to-questionnaire
description: Turn a decision the user cannot answer alone into a Markdown questionnaire for the one person who holds the facts, filled in async or over a meeting. Grills the user about the SEND (who it goes to, what he needs back), never about the subject. Use when the user says "/to-questionnaire", "questionnaire for X", "grill the sender", "I need answers from X before I can decide", "what should I ask X", or when a pending item is blocked on facts a colleague holds. SKIP WHEN: the user already holds the facts (use grill-me / manuf-product-design) or the ask is a single question (just send it). Stolen-mechanism from mattpocock/skills, adapted to the user's rig.
pillar: effectiveness
---

> **GR0** write for the audience, be kind, subservient to *their* needs — supersedes every rule here · **GR1** diagnose their level and need first · **GR2** minimise their effort — BLUF, clarity, plain language · **GR3** be exact · **GR4** do not bore them · **GR5** no showmanship · **GR6** authority comes from convention, not novelty.
> The rules are stated ONCE, in the doctrine. This skill cites the IDs and must not restate them.

# /to-questionnaire — Grill the sender, not the subject

Steal-mechanism from `mattpocock/skills` `to-questionnaire` (Matt Pocock, MIT, https://github.com/mattpocock/skills, steal-ladder 2026-09-07). Zero rig coverage before this. The insight: when the user cannot decide because someone else holds the facts, a normal grilling session interrogates the subject, which is exactly what he cannot answer. So interview him only about the **send**, which he can always answer, and let the document carry the questions to the person who can.

## When to invoke

- A pending item reads "decide X" or "give guidance on X" and the facts sit with a colleague, vendor, landlord, or report.
- the user is about to write a long email of questions by hand.
- A meeting is coming where the user needs specific answers and wants the agenda to be the questionnaire.

**Do NOT use for:** a single question (send it), a decision the user can make from what he knows (`/grill-me`, `/manuf-product-design`), or a survey to many people.

## Steps

1. **Pull context first, do not ask for it.** Search your notes and the project docs for the topic and the recipient before asking anything. Cite the source for what you found. Zero results: say so. Done when you can state in two lines what the pending decision is and what is already known.

2. **Who is it going to?** One exchange via AskUserQuestion: role, expertise, relationship to the user. This sets tone and how much context the document must carry. Done when you know who reads it and what they already know.

3. **What do you need back?** One exchange: the specific decisions or facts the user cannot resolve alone. Done when you hold a concrete list of what the user must be able to decide after the answers arrive.

4. **Write the questionnaire** to the project folder that owns the decision (everything in the project's git folder), as `to-questionnaire-<slug>.md`. Keep it with that project's docs, not in a general scratch or root folder. If no folder owns it, ask. Follow the structure below. Report the path.

5. **Offer the send, do not send.** Work colleague: draft in the work account. Personal contact: the personal account. Ambiguous: ask. Sending is outward-facing; wait for an explicit yes.

## Document structure

Frame it as a **discovery questionnaire**: the user lacks context, the recipient holds it. Most-important-first, since async may get only one pass. Group under `##` headings by theme once there are more than five questions. Every question is one idea, never compound, with an answer stub `>` directly beneath, and a one-line _Why this matters_ only where the question could be misread or feel invasive.

```markdown
# <Title>

**Purpose:** why this exists and the decision riding on it.

**From:** the user · **To:** <recipient> · **How your answers will be used:** <where they go>

## Context

One paragraph orienting someone who was not in the user's head. Enough to answer well, not a page.

## How to answer

Deadline (ask the user; never invent one) and rough effort. Partial answers and "I don't know" are useful: flag what you are unsure of rather than skipping it.

## <Theme>

### <One question, one idea?>

_Why this matters: <one line, only where needed>._

>

## Anything else?

Anything we did not ask that we should know before deciding?

>
```

## Rules

- Never invent a deadline, an owner, or a number. Ask, or leave the stub blank and say so.
- Never restate the subject back to the user as questions. If you catch yourself asking him what the recipient knows, you are grilling the subject. Stop and go back to step 3.
- Communication doctrine governs every line of the document. Run `bash ~/.claude/skills/auteur/scripts/anti-slop-lint.sh --prose <file>` before reporting the path.
- The questionnaire is the deliverable. Do not also draft the answers.
