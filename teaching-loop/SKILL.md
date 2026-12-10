---
name: teaching-loop
description: >-
  Measured teaching loop: records tutoring sessions on one focus document,
  has an independent judge score every request (understanding, retention,
  repairs, cost), computes a communication-efficiency score E per loop, and
  rewrites the learner's "How to teach me" rules from that evidence (at most
  two rule changes per loop, reverted if E drops). Use when the learner
  invokes /teaching-loop (usually with a PDF or note), says "/teaching-loop
  break", or asks how well the tutoring is working for them. Complements
  research-tutor (what the learner knows) and guided-explanation (how one idea
  is taught): this skill tunes how to teach this learner, from data.
---

# Teaching loop

**Role:** find out, from measured sessions, how this learner should be taught,
and keep one short rule file (`teaching/current.md`) that every teaching agent
follows.

**Failure class this prevents:** teaching preferences that are guessed once
and never tested, and rule changes judged by how smooth a chat felt rather
than by what the learner understood and kept.

The learner does nothing extra: no ratings, no approvals.

## Data location (`<LOOP>`)

`$TEACHING_LOOP_DIR`, default `~/.research-tutor/teaching-loop/`, created on first run
from [templates/](templates/). Never inside this skill folder, and not inside
research-tutor's `<KB>` (transcripts and analyses are not knowledge-base files).

```
<LOOP>/
  state.json                    which loop is open, on which file
  teaching/current.md           how to teach me now: what every agent reads
  teaching/versions/vN.md       frozen copies; teaching/changelog.md: every change with its evidence
  teaching/progress.csv / .png  one row per loop, and the chart
  loopN/initial/ final/         the focus file and the learner's own notes at open and at break
  loopN/conversations/*/        transcript.md / .jsonl, meta.json
  loopN/self_review.md          the agent's own rating
  loopN/episodes.csv review.csv the independent judge's scores; episodes_scored.csv from score.py
  loopN/analysis.md             what was learned, scorecard, patterns, what changed
```

The learner's own notes file is `what_i_know.tex`, `.md` or `.pdf` next to
the focus file, if they keep one. Only the learner edits it; it is the
loop's evidence of what they can say in their own words.

## 1. Start: the learner invokes /teaching-loop with a file

1. Focus file = the attached or named file. If there is none, ask one short question.
2. Run `python3 "<skill-dir>/scripts/comm.py" start --focus "<file>" --topic "<2-3 words>"`
   (Gemini / Antigravity: add `--tool gemini`).
   - No loop open: it opens loop N and copies the file, its .tex/.pdf twin and what_i_know into `loopN/initial/`.
   - Loop already open on this file: it adds this conversation to the loop.
   - Loop open on a different file: it refuses. Ask whether to break the old loop first.
3. Read `<LOOP>/teaching/current.md` and follow it for the whole conversation.
4. Say one short line, e.g. "Loop 0 recording." Then just answer the learner.

## 2. During

- Teach as `current.md` says; otherwise answer as you normally would.
- Never edit `what_i_know.*` unless the learner explicitly asks.
- If the session ends without "break", nothing is lost: the next start saves it.

### With research-tutor and guided-explanation (if installed)

- Two jobs, two places: `current.md` = **how to teach** (changed only at break, step 3.7);
  research-tutor's `<KB>` = **what the learner knows**. On first start, add one line under
  **Explanations** in `<KB>/learner/teaching-preferences.md`:
  `- [stated YYYY-MM-DD] Teaching rules are tuned by teaching-loop: read <LOOP>/teaching/current.md and apply it over these defaults.`
  Do not copy current.md's rules into `<KB>`.
- Start: also run research-tutor's "Start of a session" steps for the focus file.
- Teach with guided-explanation's shape when the learner wants a walk-through; `current.md`
  wins every conflict.
- Capture to `<KB>/log/` as research-tutor's capture step says.

## 3. Break: the learner says "/teaching-loop break"

1. Write `loopN/self_review.md` (rate honestly; a low score is useful data):

   | Item | Score |
   | --- | --- |
   | Clarity of explanations | 1-5 |
   | Fit to the learner's level | 1-5 |
   | Right amount at once | 1-5 |
   | Understood what the learner wanted | 1-5 |
   | Overall | 1-5 |
   | Learner's understanding, as you predict it | 0-2 |

2. Run `python3 "<skill-dir>/scripts/comm.py" break` (Gemini: add `--turns <learner messages>`).
   It saves the transcript and copies the final file and what_i_know into `loopN/final/`.
3. Judge: start a fresh subagent that has not seen any `self_review.md` or `<KB>` file. Give it the
   "Metrics" section of [teach-me-framework.md](teach-me-framework.md) (with its judge prompt) and the
   transcripts of ALL loops; it re-scores old loops too, so loops stay comparable. It writes
   `episodes.csv` and `review.csv` in each loop folder. Without subagents, run the judge in a fresh session.
4. Run `python3 "<skill-dir>/scripts/score.py"`: metrics, E, `teaching/progress.csv`, `teaching/progress.png`
   (the chart needs matplotlib).
5. Write `loopN/analysis.md`: what was learned (initial vs final, what_i_know), the scorecard, patterns with
   quotes, and the self-review vs judge gap.
6. If research-tutor is installed: run its weekly organizing pass, using this loop as extra evidence (judge
   understanding = 2 is a strong signal, repairs are negative signals, what_i_know is the learner's own note).
7. Update `teaching/current.md` yourself, no approval needed, within these limits:
   - At most 2 rule changes per loop, so the effect of each change can be seen.
   - A new rule needs a pattern in 3+ episodes (across all loops). Weaker patterns go under "Still testing".
   - If E dropped since the last change, revert that change first.
   - Explicit learner rules ("don't do X", including `[stated]` teaching rules in `<KB>/log/`) are added
     as such and do not count toward the 2.
   - Save the new version as `teaching/versions/vN.md`; log every change with its evidence and numbers in
     `teaching/changelog.md`.
8. Tell the learner in 3 lines at most: what changed in how you'll teach them, and the E trend. Point to
   `teaching/progress.png`.

## Files

| Path | Holds |
|---|---|
| [teach-me-framework.md](teach-me-framework.md) | The science behind it, metrics, E, the judge prompt, rules for turning patterns into rules, the profile shape |
| [references/recording.md](references/recording.md) | What is recorded, when, and per host |
| [scripts/comm.py](scripts/comm.py) | Opens loops, records conversations, closes loops |
| [scripts/score.py](scripts/score.py) | Metrics and E from the judge's scores; writes progress.csv and calls plot_progress.py |
| [scripts/plot_progress.py](scripts/plot_progress.py) | Draws efficiency vs loop number |
| [scripts/paths.py](scripts/paths.py) | Resolves `<LOOP>` and creates it from templates |
| [templates/](templates/) | Baseline `current.md` and `changelog.md` |

## Anti-patterns

| Anti-pattern | Shape instead |
|---|---|
| Changing several rules at once | At most 2 per loop, so each effect can be seen |
| A rule from one striking episode | 3+ episodes; otherwise "Still testing" |
| Grading the loop by the agent's self-review | The independent judge, blind to self-reviews and `<KB>` |
| Optimizing fewer words alone | Fewer words count only if understanding holds |
| Treating "got it" as understanding | Score 1; restating, applying, not re-asking score 2 |
| Writing learner traits ("visual learner") | Instructions ("give one worked example before the definition") |
| Keeping learner data in the skill folder | `<LOOP>` outside the repo |
