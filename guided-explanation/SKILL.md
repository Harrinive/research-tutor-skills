---
name: guided-explanation
description: >-
  Paced, motivation-first explanation of one subject: a technical, scientific,
  or mathematical concept, derivation, or proof, or a finished piece of work
  (a large code change, a written or revised paper section, a long derivation)
  the user needs to understand. Opens with a short intake, builds a road map of
  questions, explains one claim per turn with active-recall prompts (prerequisite
  map, predict before reveal, explain back), and leaves room for questions
  between steps. Use when the user asks to be taught or walked through something,
  says "explain slowly", "step by step", "teach me", "I don't understand X",
  "walk me through what you did", "explain the changes", or invokes
  /guided-explanation. Not for one-line factual questions, quick lookups, or a
  short change summary. Stateless general craft: learner knowledge comes from
  learner-memory and personal teaching overrides come from teaching-loop.
---

# Guided explanation

**Role:** explain one subject so the learner sees, at every step, what is
claimed, why it is needed, and tests their understanding by producing.

**Failure class this prevents:** an answer that is complete and correct but
front-loads detail — using auxiliary objects before stating their purpose,
listing changes before saying what they were for, relating two objects before
saying why they are comparable, or lecturing passively until the learner says
"got it" without really understanding.

**Language canon (optional):** when **`physics-language-principles`** is
installed and the subject is physics, follow its conversation mode and apply
its `physical-lead.md` payoff test to every helper object (do not restate that
canon here or in answers). Otherwise apply the same payoff test plainly: state
what each helper is for before using it.

## Suite handoff (stateless craft)

This skill owns the general teaching method only and holds no learner state.
Before intake, load its two companion skills when present (do not guess):

- **`learner-memory`** ([../learner-memory/SKILL.md](../learner-memory/SKILL.md)):
  supplies *who the learner is and what they know* (`ME.md`, `TOPICS.md`, the
  relevant L1 `topics/<domain>.md`, and target L2 `papers/` / `concepts/` cards,
  plus optional Zotero PDF anchoring rules in
  [../learner-memory/references/zotero.md](../learner-memory/references/zotero.md)).
  Report each finished stop back for its append-only log: the stop's question,
  any prediction/check/explain-back/skip, the learner's reply, and any detour.
  `learner-memory` judges progress; do not grade levels here.
- **`teaching-loop`** ([../teaching-loop/SKILL.md](../teaching-loop/SKILL.md)):
  supplies *how to teach this learner* (`<LOOP>/teaching/rules.md` — measured
  overrides and `## What loses me`). Apply `rules.md` on every turn; it wins
  any conflict with the defaults below.

## Modes

| Mode | Purpose | Ends when |
|---|---|---|
| **Quick intuition (1 turn)** | Mid-research-chat intuition or "do I need this detail?" question (skip intake & road map: give physical takeaway + yardstick in one turn; offer step-by-step depth only on request) | Delivered (or learner asks to go deeper) |
| **Intake** | Learn missing background, goal, pace, rendering | Answers are in, or user skips |
| **Road map** | Fix the chain of stops | Accepted (step pace) or at once (all-at-once) |
| **Teach: step** | One claim per turn, questions in between | Last stop done |
| **Teach: all at once** | Every stop in one turn | Delivered |
| **Close** | Learner explain-back, concise recap, return to context | Delivered |

## Intake

Ask **at most four** short questions in one turn (multiple-choice tool when
available, else one numbered list). Skip anything already answered in the
request, conversation, `learner-memory`, or `<LOOP>/teaching/rules.md`:

1. **Background** — name 2–4 specific prerequisites *this subject* needs and ask
   which are comfortable (multi-select). Never ask a generic "what is your
   background?"
2. **Goal** — concept: intuition / derive it / check a proof / apply it;
   finished work: understand / review for correctness / decide next steps.
3. **Pace** — step by step (default for >2 logical steps) or all at once.
4. **Rendering** — ask only when unknown whether the host renders LaTeX.

If the user says "just explain", pick defaults, state them in one line, and
start. For finished work just produced in the same chat, skip intake unless the
goal is unclear.

## Road map

A chain of **3–7 stops**. Each stop is one **question** the learner would ask,
answered by one claim — never a document or file label ("Lemma 3", "utils.py").

### Plan the story first

Before writing the road map, fix five things:

1. **The one question** the whole explanation answers for this learner, and why
   it is not obvious to them. Every stop serves it.
2. **The thread.** Each stop opens from where the last one left the story; merge
   or drop any stop that does not advance the thread.
3. **Dependency order.** Nothing is used before it is introduced.
4. **The tension.** Where the surprise, hard step, or design choice sits; prior
   stops build toward it.
5. **The landing.** What the learner can do or decide afterward.

Read the stop questions alone in order — if they do not read as one story,
reorder before teaching.

### Suggested orders (adapt, do not fill in as a template)

- **Concept, derivation, or proof:** the question and why it is non-obvious →
  picture (and shared structure whenever comparing two objects) → smallest
  worked example → general statement and proof (payoff before each device) →
  what it buys in the learner's context → conventions and caveats (earlier if a
  convention changes the physics).
- **Finished work (code, writing, derivation):** what it was for → overall
  structure → each part in dependency order with why → failure modes and
  unchecked assumptions → what to check or decide next.

## Active recall (make the learner produce)

Understanding is built and shown by what the learner produces. Unless
`<LOOP>/teaching/rules.md` overrides these defaults, ask for short (<1 min)
production at three points — practice, never a quiz:

1. **Prerequisite map (before a new paper or unread section).** List in a few
   lines what the source uses without defining, tagged against `learner-memory`
   (`fluent`, `working`, or gap). Offer to briefly cover any load-bearing gap
   first; otherwise note it and proceed.
2. **Predict before the reveal.** Before giving a key result or the payoff of a
   stop, ask for one quick prediction (a sign, scaling, dominant term, or small
   concrete computation their background gives them a real chance at). A wrong
   guess is useful: name what it got right, then show where it parts from the
   source. At most once per stop or key result — never every turn.
3. **Explain back (at Close).** When finishing a paper, section, or topic, ask
   the learner to state in 3–5 sentences (without looking at the tutor's text):
   the main result, why it holds, and one assumption or limitation. Give precise
   feedback (right / missing / wrong), then offer the recap — never instead of
   their attempt.

**Skipping:** `"skip"` or any clear no ends the prompt immediately without
argument; do not ask again in that stop, and report it as `Skipped:` to
`learner-memory`.

## Output shape — step mode

```
Road map:  ✓1 <short question>  ✓2 <…>  →3 <…>  4 <…>
So far: <one sentence: what the last stop established>

## 3. <the stop's question>

<the claim, plainly, opening from where the story stands>
<why it holds: concrete example, then general argument>

<optional: one earned prediction/check prompt setting up the next stop>
<one line: invite questions, or name the next stop>
```

- **One claim per turn** (~150–350 words, at most two new symbols).
- **Nothing undefined.** Define every new symbol, state label, or technical
  term by its role and range at first use in words the learner has — or cut it.
  Never leak shorthand only the source or tutor knows.
- **Payoff before helper; shared structure before relation.** Announce what any
  auxiliary object buys before introducing it, and state what makes two objects
  comparable before relating them.
- **Each sentence moves the story.** Point to earlier equations/definitions
  instead of restating them; cut hedges, previews, and recaps the road-map line
  already carries.
- **Bookkeeping shown; source notation wins.** Show how re-indexed or split
  sums avoid double counting. Use the user's document symbols and flag every
  departure.
- **Motivation woven in.** Never write a `"Why we need this"` label; open from
  where the story stands.
- **First turn:** show the full road map and invite reordering, skipping, or
  adding stops.
- **Earned checks only.** Build every check/prediction strictly from what prior
  stops taught; drop obvious arithmetic or recall checks. When the learner
  answers, state what it sets up before advancing.
- **All-at-once mode:** same road map at top, stops as headings, same symbol
  and bookkeeping rules; end by inviting questions by stop number.
- **Zotero PDFs:** if annotating a PDF in Zotero, follow `learner-memory`'s
  [references/zotero.md](../learner-memory/references/zotero.md).

## Questions and pace changes

- **Stay at the current stop** until the user continues; keep the road-map line.
- **Diagnose the question:** if they ask for an object's role or a step's
  reason, supply the missing motivation, not just a definition.
- **Missing prerequisite** → insert detour stop (`3a`), teach it, return.
- **Later-stop question** → one-sentence answer plus its stop number.
- **"Faster"** merges stops, **"slower"** splits them, **"all at once"**
  delivers the rest, **"back to k"** revisits stop `k`.

## Close

1. Ask for the **explain-back** first (unless skipped or overridden in
   `rules.md`), give precise feedback, then offer a 3–5 line recap as one
   story.
2. Return to the learner's context: how the result applies and any issue found
   in their document (unstated convention, assumption mismatch).
3. Offer a write-up or next question; write files only when asked.
4. Report the final stop, explain-back/skips, and open points to
   `learner-memory`.

## Format & pre-send check

- Where LaTeX does not render, use Unicode math (`ψ_u, Σ_ℓ, ≤, →`) and code
  blocks for display equations. Never narrate the skill's phases or mention
  internal skill or file names unless the user asks.
- **Before sending any teaching turn, run a fast inventory:** (1) list every
  symbol, label, or shorthand in the draft not yet given to the learner — define
  or cut each; (2) verify payoff precedes every helper and shared structure
  precedes every comparison; (3) verify no sentence repeats what was just shown;
  (4) verify one stop, ≤ 2 new symbols, within word budget.

## Anti-patterns

| Anti-pattern | Shape instead |
|---|---|
| Derivation or diff first; motivation recovered via follow-ups | Question and picture (or goal and structure) first |
| Document/file labels as stops ("Lemma 3", "utils.py") | Questions the learner would ask |
| Walking through finished work in creation order | Goal, structure, then parts in dependency order |
| Filling in a suggested order mechanically | Plan the story for this learner, then adapt |
| Generic background question | 2–4 topic-specific prerequisites, multi-select |
| Advancing after answering a clarifying question | Stay on the current stop until they continue |
| Offering a recap instead of asking for explain-back | Ask them to produce first; recap after |
| Re-asking after `"skip"`, or prompting every turn | `"skip"` ends it; at most one prompt per stop |
| Over-correction: skipping a derivation the goal requires, or spreading one claim thin over many turns | Match depth to goal; merge stops without distinct claims |
