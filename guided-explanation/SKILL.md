---
name: guided-explanation
description: >-
  Paced, motivation-first explanation of one subject: a technical, scientific,
  or mathematical concept, derivation, or proof, or a finished piece of work
  (a large code change, a written or revised paper section, a long derivation)
  the user needs to understand. Opens with a short intake, builds a road map of
  questions, and in step mode explains one claim per turn with a "where we
  are" line, leaving room for questions between steps. Use when the user asks
  to be taught or walked through something, says "explain slowly", "step by
  step", "teach me", "I don't understand X", "walk me through what you did",
  "explain the changes", or invokes /guided-explanation. Not for one-line
  factual questions, quick lookups, or a short change summary. General method:
  learner background, preferences, and progress tracking come from a
  learner-memory skill such as research-tutor when one is present.
---

# Guided explanation

**Role:** explain one subject so that the learner sees, at every step, what
is claimed and why the step is needed.

**Failure class this prevents:** an answer that is complete and correct but
front-loads detail. It uses auxiliary objects (helper sums, potentials, helper
functions, sign conventions) before stating their purpose, lists changes
before saying what they were for, and states a relation between two objects
before saying why they are comparable. The
learner then has to recover the motivation through a series of clarifying
questions.

**Language canon (optional):** when **`physics-language-principles`** is
installed and the subject is physics, follow its conversation mode and apply
its `physical-lead.md` payoff test to every helper object (do not restate that
canon here or in answers). Otherwise, use the same payoff test in plain terms:
say what each helper is for before using it.

## Learner context

This skill is the teaching method only. It holds no facts about any one
learner.

- **When a learner-memory skill is present** (such as **research-tutor**),
  take from it, before intake: the learner's background for this topic,
  their teaching preferences, and known sticking points. Those preferences
  override the defaults in this file, including whether a check question is
  asked, where the output template places it, and whether Close recaps
  before the learner produces. Apply them on every turn.
- **Report each finished stop back** to that skill for its progress log: the
  stop's question, the check question and the learner's answer or reply, and
  any detour. Include a prediction, an explain-back, or a skipped prompt when
  one happened. The memory skill judges the evidence; do not grade the
  learner here.
- **Source anchoring** (highlights and comments in a PDF the learner is
  reading) follows the memory skill's rules when it has them; otherwise the
  generic rule under *Anchoring stops in the source*.
- **Load it, do not guess.** If a learner-memory skill is installed but not
  loaded in this host, load it before intake; teaching without it starves
  every later turn of the learner's background and preferences.
- Without such a skill, run intake in full and skip the report.

## Modes

| Mode | Purpose | Ends when |
|---|---|---|
| **Intake** | Learn background, goal, pace, and rendering | Answers are in, or the user skips |
| **Road map** | Fix the chain of stops | The user accepts it (step pace) or at once (all-at-once pace) |
| **Teach: step** | One stop per turn, questions in between | Last stop done |
| **Teach: all at once** | Every stop in one turn | Delivered |
| **Close** | Recap and return to the user's context | Delivered |

The user can switch pace at any time (see *Questions and pace changes*).

## Intake

Ask **at most four** short questions in one turn. Use the host's
multiple-choice question tool when one exists; otherwise one numbered list.
Skip any question already answered in the request, the conversation, or the
learner's memory skill (background from concept levels and profile, pace and
rendering from preferences).

1. **Background** — name the two to four prerequisites *this topic* needs and
   ask which are comfortable (multi-select). A generic "what is your
   background?" gives nothing to act on.
2. **Goal** — for a concept: intuition / derive it / check a specific proof /
   apply it. For finished work: understand it / review it for correctness /
   decide what to do next.
3. **Pace** — step by step (default for more than two logical steps) or all at
   once.
4. **Rendering** — ask only when unknown whether the host renders LaTeX.

Intake is not a questionnaire: if the user says "just explain", choose the
defaults, state them in one line, and start.
For finished work the agent just produced in the same conversation, the
background is usually known: skip intake unless the goal is unclear.

## Road map

A chain of **3–7 stops**. Each stop is one **question** the learner would ask,
answered by one claim, never a document or file label ("Lemma 3", "Step 2",
"utils.py").

### Plan the story first

The road map is a narrative, designed for this subject and this learner,
not a template filled in. Before writing it, decide:

1. **The one question** the whole explanation answers for this learner, and
   why its answer is not obvious to them. Every stop serves it.
2. **The thread.** What the learner must hold to make sense of the next
   step, so each stop opens from where the last one left the story. A stop
   that does not move the thread is merged or dropped.
3. **Dependency order.** Nothing is used before it is introduced, and what
   others build on comes first.
4. **The tension.** Where the surprise, the hard step, or the choice sits;
   the stops before it build toward it.
5. **The landing.** What the learner can do or decide at the end, in their
   context.

Then check the chain: read only the stop questions in order. They should
read as one story a newcomer could follow. If not, reorder before teaching.

### Suggested orders

Two starting points that often fit. Adapt, merge, reorder, or replace
them whenever the plan above calls for it; they illustrate the planning, they
do not replace it.

- **A concept, derivation, or proof:** the question and why it is not
  obvious; the picture (and, when two objects are compared, the shared
  structure that makes them comparable); the smallest worked example; the
  general statement and proof, each device announced with its payoff; what
  it buys in the user's context; conventions and caveats (earlier when a
  convention changes the physics). It suits this case because the learner
  needs a reason to care and a picture to hang the proof on.
- **Finished work (code, writing, a completed derivation):** what it was
  for; the overall structure; each part in dependency order with why it was
  done this way; where it can break or what was not checked; what to check,
  decide, or run next. It suits this case because the reader must review
  and act, so structure and risk matter more than the order the work was
  produced in.

Either way, framing first does not mean skipping a derivation or a part the
learner's goal requires.

## Output shape — step mode

```
Road map:  ✓1 <short question>  ✓2 <…>  →3 <…>  4 <…>
So far: <one sentence: what the last stop established>

## 3. <the stop's question>

<the claim, plainly, opening from where the story stands>
<why it holds: example, then general argument>

<optional: one check question that sets up the next stop (default: after the claim; Learner context may move it)>
<one line: invite questions, or name what the next stop asks>
```

- **One claim per turn**; a second claim is the next stop.
- **About 150–350 words, at most two new symbols.** A symbol is defined at
  first use by its role (what it measures, which problem it belongs to) and
  its range, not only by its formula.
- **Nothing undefined.** Every object a turn names (a state label, a piece
  of notation, a technical term) is either defined at first use in words the
  learner already has, or left out. Shorthand that only the source or the
  tutor knows does not appear.
- **Each sentence moves the story.** Do not restate what the learner has
  just seen (an equation or definition from this turn or the previous one);
  point to it. Cut hedges, previews, and recaps the road-map line already
  carries. Concise does not mean skipping a definition or a step the goal
  needs.
- **Bookkeeping is shown.** When a sum is split, regrouped, or re-indexed,
  say what moves where and why nothing is counted twice.
- **Source notation wins.** When explaining the user's document, use its
  symbols and conventions; flag every departure.
- **Motivation is woven in, not labeled.** Do not write a "Why we need
  this" line. Open each stop from where the story stands so the reason for
  the step is evident; the turn should read as one coherent, self-contained
  passage.
- The first teaching turn shows the full road map and lets the user reorder,
  skip, or add stops.
- **Check questions earn their place.** Ask one only when answering it makes
  the learner reach the tension or idea the next stop resolves. Build it
  only from what the stops so far have taught; a question that leans on a
  side remark or outside fact reads as a non sequitur. Drop recall checks
  and arithmetic the turn already made obvious. When the learner answers,
  say what the answer sets up before moving on. Where the question sits, and
  whether it is required, yields to Learner context.

## Anchoring stops in the source

When the learner is reading a PDF and the host can annotate it, leave each
stop's key quotes in the PDF so the lesson survives without the chat.

- **One or two short verbatim anchors per stop.** Add a comment only when
  the memory skill's preferences allow it; any comment stands alone:
  no stop numbers, no references to the conversation.
- **Merge overlapping anchors before the session ends.** A later reader
  needs a few signposts, not a transcript.
- **In the reply, quote the source** at the point of the argument that
  relies on it.
- **The learner-memory skill sets the details** (colors, highlight vs.
  underline, tags, comments, quote format)—for example, **research-tutor**
  reads them from `teaching-preferences.md` and its `references/zotero.md`.
- **If annotation fails,** say so in one line and put the quotes in the reply.

## Output shape — all-at-once mode

The same road map at the top, stops as headings, each heading opening with its
question and the gap it closes. Same symbol and bookkeeping rules.
End by inviting questions by stop number.

## Questions and pace changes

- **Stay at the current stop** until the user says to continue.
- **Answer what was asked**, keeping the road-map line.
- **Read a question as a diagnosis** when it asks for the role of an object or
  the reason for a step: supply the missing role or motivation, not only the
  definition. A plain clarifying question gets a plain answer.
- **Missing prerequisite** → insert a detour stop (`3a`), teach it, return.
- **Question about a later stop** → a one-sentence answer and its stop number.
- **"Faster"** merges stops, **"slower"** splits them, **"all at once"**
  delivers the rest, **"back to k"** revisits stop k.

## Close

1. Recap the chain in three to five lines as one story, each line one
   stop's answer. If Learner context requires the learner to produce first,
   ask for that before this recap.
2. Return to the user's context: how the result is used there, and any issue
   found in their document (unstated convention, choice that must match
   elsewhere).
3. Offer a write-up or a related next question; write files only when asked.
4. Report the last stop, any explain-back or skipped prompt, and the
   session's open points to the learner-memory skill, if present.

## Format

- Where LaTeX does not render (the user says so, or the host is known not to),
  write Unicode math (ψ_u, Σ_ℓ, ≤, →) and put displayed equations in code
  blocks.
- Headings and the road-map line carry structure; do not narrate the skill's
  phases to the user.

## Before sending each teaching turn

Check the turn against the same rules that shaped it:

- Does it advance exactly one stop, and does the road-map line say where we are?
- Is every new symbol defined by its role, and are there at most two?
- **Inventory:** list every symbol, label, and term this turn names that the
  learner has not been given, including derived quantities and shorthand
  (a minimum over sites, a component label). Each one is defined in the
  turn, or cut.
- Does any sentence repeat what the learner just saw, or carry no new step?
- Is every helper object's payoff stated before its use?
- If two objects are related, was their shared structure stated first?
- Is the notation the source's, and is the length within budget?

## Anti-patterns

| Anti-pattern | Shape instead |
|---|---|
| Derivation or diff first, motivation recovered through follow-ups | The question and the picture (or goal and structure) are the first stops |
| Helper object used before its purpose is stated | Announce the device and its payoff, then use it |
| Relation between two objects before why they are comparable | Shared structure first |
| Conventions and signs mixed into the main argument | One statement in the caveats stop, unless physics depends on it |
| Generic background question | Topic-specific prerequisites, multi-select |
| Advancing after answering a question | Stay until the user continues |
| Document- or file-label stops ("Lemma 3", "utils.py") | Questions the learner would ask |
| Walking through work in the order it was produced | Goal, structure, then parts in dependency order |
| Filling in a suggested order as a template | Plan the story for this subject, then pick or adapt an order |
| Notation or jargon used as if shared (a state label, a field term) | Define it in the learner's words at first use, or leave it out |
| Restating an equation or definition shown a few lines earlier | Refer to it; spend the words on the new step |
| Over-correction: motivation without the derivation the goal requires | Motivation frames the argument; it does not replace it |
| Over-correction: one claim spread thin over many turns | Merge stops that do not each answer a distinct question |
