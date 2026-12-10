---
name: teaching-loop
description: >-
  Measured teaching loop: records tutoring sessions on one focus document,
  has an independent judge score every request (understanding, retention,
  repairs, cost), computes a communication-efficiency score E per loop, and
  rewrites the learner's "How to teach me" rules from that evidence (at most
  two rule changes per loop, reverted on confirmed E drop). Use when the learner
  invokes /teaching-loop (usually with a PDF or note), says "/teaching-loop
  break", or asks how well the tutoring is working for them. Complements
  research-tutor (what the learner knows) and guided-explanation (general
  teaching canon): this skill measures and tunes learner-specific rules from data.
---

# Teaching loop

**Role:** find out, from measured sessions, which learner-specific teaching rules
actually work for this learner, and maintain one short rule file
(`teaching/current.md`) that every teaching agent follows.

**Failure class this prevents:** teaching preferences that are guessed once
and never tested, and rule changes judged by how smooth a chat felt rather
than by what the learner understood and kept.

The learner does nothing extra: no ratings, no approvals.

## Data location (`<LOOP>`)

Loop data lives in a directory (`<LOOP>`) resolved in this order (mirroring
`research-tutor`'s `<KB>`):

1. `$TEACHING_LOOP_DIR`, if set.
2. `<skill-dir>/loop-data/`, if that directory already exists (supports private
   dotfiles/skills monorepos; gitignored and stripped when publishing).
3. `~/.research-tutor/teaching-loop/` (default for shared installs — keeps
   personal data outside the skill repo so `git pull` updates never conflict).

Created on first run from [templates/](templates/). Never inside
`research-tutor`'s `<KB>` (transcripts and analyses are not knowledge-base files).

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
   (Gemini / Antigravity: add `--tool gemini`; other hosts: `--tool other`).
   - No loop open: it opens loop N and copies the file, its `.tex`/`.pdf` twin, and `what_i_know.*` into `loopN/initial/`.
   - Loop already open on this file: it adds this conversation to the loop (or continues the open conversation if the host transcript matches).
   - Loop open on a different file: it refuses. Ask whether to break the old loop first.
3. Read `<LOOP>/teaching/current.md` and follow it for the whole conversation.
4. Say one short line, e.g. "Loop 0 recording." Then just answer the learner.

## 2. During

- Teach as `current.md` says; otherwise answer as you normally would.
- Never edit `what_i_know.*` unless the learner explicitly asks.
- If the session ends without "break", nothing is lost: the next `start` saves it.

### With `research-tutor` and `guided-explanation` (if installed)

Load [../research-tutor/SKILL.md](../research-tutor/SKILL.md) and
[../guided-explanation/SKILL.md](../guided-explanation/SKILL.md) rather than
paraphrasing them:

- **Three jobs, zero duplication:**
  - `guided-explanation` owns the **general teaching canon** (motivation-first, payoff before helpers, road map, nothing undefined, 150–350 words / at most 2 symbols).
  - `research-tutor` (`<KB>`) owns **who the learner is and what they know** (`learner/profile.md`, concept levels, paper progress, `learner/stuck-points.md`).
  - `teaching-loop` (`current.md`) owns **only measured learner-specific overrides and additions** (changed only at break, step 3.7). Do **not** repeat `guided-explanation`'s universal defaults, do **not** duplicate `learner/profile.md`, and route topic-specific difficulties to `<KB>/learner/stuck-points.md`.
- On first start, add one line under **Explanations** in `<KB>/learner/teaching-preferences.md`:
  `- [stated YYYY-MM-DD] Teaching rules are tuned by teaching-loop: read <LOOP>/teaching/current.md and apply it over defaults.`
  Do not copy `current.md`'s rules into `<KB>`.
- Start: also run `research-tutor`'s "Start of a session" steps for the focus file.
- Teach with `guided-explanation`'s shape when the learner wants a walk-through; `current.md` wins any conflict.
- Capture to `<KB>/log/` as `research-tutor`'s capture step says.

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

2. Run `python3 "<skill-dir>/scripts/comm.py" break` (Gemini: add `--turns <learner messages>` if the count is off).
   It saves the transcript and copies the final file and `what_i_know.*` into `loopN/final/`.
3. **Judge:** start a fresh subagent that has not seen any `self_review.md`, `analysis.md`, `teaching/current.md`, or `<KB>` file. Hand it [references/judge.md](references/judge.md) and **all allowed inputs across every loop**: `loopN/conversations/*/transcript.md`, `loopN/initial/*`, and `loopN/final/*`. It re-scores old loops too so loops stay comparable, writing `episodes.csv` and `review.csv` in each loop folder. Without subagents, run the judge in a fresh session.
4. Run `python3 "<skill-dir>/scripts/score.py"`: validates judge CSVs, computes metrics and E, writes `teaching/progress.csv`, and draws `teaching/progress.png` (skips the chart cleanly if `matplotlib` is not installed).
5. Write `loopN/analysis.md`: what was learned (`initial/` vs `final/`, `what_i_know.*`), the scorecard, patterns with quotes, and the self-review vs judge gap.
6. If `research-tutor` is installed: run its weekly organizing pass ([../research-tutor/weekly-organizing.md](../research-tutor/weekly-organizing.md)), using this loop as extra evidence (judge `understanding = 2` is a strong signal, `repairs` are negative signals, `what_i_know.*` is the learner's own note).
7. Update `teaching/current.md` yourself, no approval needed, within these limits:
   - **Rule scope:** record only learner-specific, cross-session operational instructions (not traits, not one-off topic snags). When paired with `guided-explanation` and `research-tutor`, treat `current.md` as a **delta/override layer** (do not duplicate `guided-explanation` defaults or `<KB>/learner/profile.md`). Keep any `polish`-mode editing rules in their own subsection separate from `explain`-mode teaching rules.
   - **At most 2 rule changes per loop** (including Loop 0 -> v1), so the effect of each change can be seen. Leave unearned sections empty — never copy illustrative layout text from [teach-me-framework.md](teach-me-framework.md).
   - **3+ episodes to make a rule** (across all loops). Weaker patterns (seen in 2 episodes) go under `## Still testing`.
   - **Bounded revert:** if E dropped since the last change **and** understanding or repairs worsened on comparable episodes, revert that change first. If E dipped slightly on a single harder loop without worse repairs/understanding, mark the rule `on watch` and revert if it drops again on the next loop.
   - Explicit learner rules ("don't do X", including `[stated]` teaching rules in `<KB>/log/`) are added as such and do not count toward the 2.
   - Save the new version as `teaching/versions/vN.md`; log every change with its evidence and numbers in `teaching/changelog.md`.
8. Tell the learner in 3 lines at most: what changed in how you'll teach them, and the E trend. Point to `teaching/progress.png` (or `teaching/progress.csv` if no chart).

## Files

| Path | Holds |
|---|---|
| [teach-me-framework.md](teach-me-framework.md) | The science behind it, metrics, E, rules for turning patterns into rules, and the profile structure |
| [references/judge.md](references/judge.md) | Standalone judge prompt, blindness boundary, `explain`/`polish` rubric, and exact CSV schemas |
| [references/recording.md](references/recording.md) | What is recorded, when, and per host |
| [scripts/comm.py](scripts/comm.py) | Opens loops, records conversations, closes loops |
| [scripts/score.py](scripts/score.py) | Validates judge CSVs, computes metrics and E; writes `progress.csv` and calls `plot_progress.py` |
| [scripts/plot_progress.py](scripts/plot_progress.py) | Draws efficiency vs loop number |
| [scripts/paths.py](scripts/paths.py) | Resolves `<LOOP>` and creates it from templates |
| [templates/](templates/) | Baseline `current.md` and `changelog.md` |

## Anti-patterns

| Anti-pattern | Shape instead |
|---|---|
| Changing several rules at once | At most 2 per loop (including Loop 0 -> v1), so each effect can be seen |
| Copying sample layout rules into `current.md` | Leave sections empty until backed by 3+ observed episodes |
| Duplicating `guided-explanation` defaults or `<KB>/learner/profile.md` | Record only measured learner-specific overrides and additions |
| A rule from one striking episode | 3+ episodes; otherwise `## Still testing` |
| Reverting on one noisy dip on a harder paper | Revert on confirmed drop (worse understanding/repairs, or 2 loops in a row) |
| Grading the loop by the agent's self-review | The independent judge ([references/judge.md](references/judge.md)), blind to self-reviews and `<KB>` |
| Starving the judge of `initial/` / `final/` | Pass transcripts plus `initial/*` and `final/*` for every loop |
| Optimizing fewer words alone | Fewer words count only if understanding holds |
| Treating "got it" as understanding | Score 1; restating, applying, not re-asking score 2 |
| Writing learner traits ("visual learner") | Operational instructions ("give one worked example before the definition") |
| Keeping learner data in `<KB>` or publishing private `loop-data/` | Use `$TEACHING_LOOP_DIR`, private gitignored `<skill-dir>/loop-data/`, or `~/.research-tutor/teaching-loop/` |
