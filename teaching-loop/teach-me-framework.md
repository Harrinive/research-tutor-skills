# Teach Me How I Learn: A Science-Based Framework

## Overview

The output is a one-page "How to teach me" profile that every teaching agent follows whenever you ask to understand something. The profile comes from your recorded tutoring conversations (Claude Code, Gemini/Antigravity, or any agent), which an AI reads through the lens of learning science. It answers three questions: how you ask, how much text you can take in at once, and how to explain new ideas using your background.

The framework runs as a loop. You work as usual with `/teaching-loop`; every conversation is recorded;
at `/teaching-loop break` an independent AI judge scores all loops, and at most 2 teaching rules change.

```
 1. Start              -->  2. Chat             -->  3. Break                -->  4. Update rules
 /teaching-loop + PDF       sessions recorded       final copies, judge,         at most 2 changes to
 initial/ copy, rules       into the loop           score.py, analysis           teaching/current.md, by the AI
      ^                                                                                 |
      +------------------------------ next /teaching-loop: new loop -------------------+
```

`teaching/current.md` is what you keep; the rest keeps it accurate.

One design rule shapes everything: the profile aims for what makes you **remember and use** an idea later, not what feels smooth in the moment. Research shows those two often differ, so the framework looks for real evidence of understanding (restating, applying, not re-asking), not just "got it".

## What the analysis reads and writes

The files are laid out in [SKILL.md](SKILL.md#data-location-loop). For each loop, the AI uses them like this:

| Input (per conversation folder) | What the AI gets from it |
| --- | --- |
| `initial/` vs `final/` note | What changed in the note, and how much of the AI's text survived (`kept_ratio`) |
| `initial/` vs `final/` `what_i_know` | What you wrote in your own words during the loop |
| `transcript.md` | Requests, rounds to acceptance, follow-ups and repairs, words read, corrections |
| `loopN/self_review.md` | The AI's own rating, compared with an independent reviewer's rating of the same transcript |

| Output | Where |
| --- | --- |
| Scorecard, patterns, evidence | `loopN/analysis.md` |
| Episode scores | `loopN/episodes.csv`, `review.csv` (judge); `episodes_scored.csv` (`scripts/score.py`) |
| One row of metrics per loop | `teaching/progress.csv` and `progress.png` (`scripts/score.py`) |
| Rule changes (at most 2 per loop) | `teaching/current.md`, with the reason in `teaching/changelog.md` |

Loop 0 runs with no teaching rules, so it is the baseline: it seeds the first evidence-backed rules in `teaching/current.md` under the same 2-rule / 3+-episode gate as every later loop.

## The science behind it

Ten well-supported findings shape the framework. Eight map to the three questions (how you ask, how much you can take in, your background). The last two cover how to check that learning actually lasted.

| Lens | Principle | What research shows | What it means for your profile |
| --- | --- | --- | --- |
| Background | Prior knowledge (Ausubel; schema theory) | What you already know predicts what you learn next better than anything else. New ideas stick when they attach to existing ones. | Explain new ideas through analogies from fields you know. Skip what you already know. |
| Background | Expertise reversal (Kalyuga et al., 2003) | Step-by-step guidance helps beginners but slows down, and can even hurt, people who know the area. | One setting can't fit everything. The profile can carry different rules for new areas vs familiar ones. |
| Length | Working memory limits (Cowan, 2001; Sweller's cognitive load theory) | People can juggle only about 4 new pieces at once. Extra detail crowds out the main idea. | Count new ideas per reply, not just words. A long reply about familiar things can be easy; a short one with 6 new terms can be too much. |
| Length | Segmenting and signaling (Mayer) | People learn more when material comes in parts they control, with key points marked. | Give the core answer first, then offer more depth instead of sending everything at once. |
| Length | Worked and concrete examples (Sweller & Cooper, 1985; Gick & Holyoak, 1983) | Beginners learn faster from worked examples. Using the idea in a new situation needs 2+ varied examples plus the general rule. | Measure whether concrete examples before definitions actually cut repairs for this learner. |
| Length | Dual coding (Paivio; Mayer) | Words plus a relevant diagram beat words alone for almost everyone. | Note when diagrams help processes, structures, and comparisons stick. |
| Asking | Active learning (Chi & Wylie's ICAP, 2014; Chi's self-explanation, 1994) | Putting an idea into your own words or applying it teaches more than reading. | Follow-up questions and explain-backs reveal real understanding vs surface agreement. |
| Asking | Curiosity gap (Loewenstein, 1994) | Attention rises when the gap between what you know and want to know is clear and specific. | Start from the learner's actual question, not a generic textbook introduction. |
| Recall | Retrieval and spacing (Roediger & Karpicke, 2006; Cepeda et al., 2006; Dunlosky et al., 2013) | Recalling information beats rereading it. Reviews spread over days beat cramming. | Track whether concepts stay retained across later conversations. |
| Recall | Fluency illusion (Bjork & Bjork, 2011) | Smooth, easy explanations feel like learning but often don't last. | Judge rules by what you remember later, not by how good the chat felt. |

**A myth the framework avoids:** "learning styles" (visual, auditory, reading learners). Reviews such as Pashler et al. (2008) found no good evidence that matching teaching to a preferred style improves learning. The profile records what works empirically, and the content decides the format: a process gets a diagram because processes are easier to see, not because you are a "visual learner."

## Recording

`/teaching-loop` with a file opens a loop and copies the file and `what_i_know.*` (`initial/`); every chat session
on that file is recorded as a conversation in the loop. `/teaching-loop break` copies the final file and
`what_i_know.*` (`final/`) and closes the loop. You don't rate or approve anything (see [references/recording.md](references/recording.md)).

## Metrics

All metrics are read from the transcripts and `initial/` / `final/` copies by an independent AI judge (a fresh agent that
has not seen the self-reviews or `<KB>`), plus counts done by `scripts/score.py`. At every loop close the judge
re-scores ALL loops with the same rubric, so loops stay comparable even if the judge drifts.

The operational judge prompt, blindness boundary, `explain` vs `polish` tie-breaker, and exact CSV schemas live in
[references/judge.md](references/judge.md).

**Episode** = one request ("explain X" or "change Y"), from your message until you move on.
The judge marks where it starts and ends (transcript block numbers) and whether it is `explain` or `polish`.

| | Metric | Source | Definition |
| --- | --- | --- | --- |
| Cost | AI words | counted | Words in the AI's replies within the episode |
| | Rounds | counted | AI replies within the episode |
| | Your words | counted | Words you wrote within the episode |
| | New terms | judged | Concepts the AI introduced for the first time in the episode |
| | Repairs | judged | Your messages that fix a breakdown: "what do you mean", "no, I meant", "simpler", asking again |
| Value | Resolved | judged | `accepted` (you moved on satisfied), `partly`, `dropped` (gave up or changed topic) |
| | Understanding (`explain`) | judged | 0 = confused or no sign; 1 = only "ok / got it"; 2 = real evidence: you restated it correctly, applied it, built on it, or wrote it in `what_i_know.*` |
| | Retained (`explain`) | judged | 1 if you did not re-ask this concept in a later conversation (or used it correctly), 0 if you re-asked it; blank if it never came up again |
| | Kept ratio (`polish`) | judged from `initial/` / `final/` | Share of the AI's new text that survives in the file at the end of the loop |

**Communication efficiency E** (adapted from Paas & van Merriënboer, 1993):

```
value = mean(understanding / 2, retained)          for explain episodes
value = mean(resolved score, kept ratio)           for polish episodes   (accepted 1, partly 0.5, dropped 0)
cost  = mean(z(AI words), z(rounds), z(repairs))
E     = (z(value) - z(cost)) / sqrt(2)
```

z = distance from your average across ALL episodes of ALL loops, in standard deviations. E > 0 means more
value for less cost than usual. E is a composite, so the chart also shows its plain parts: AI words per
resolved request, understanding, retention, rounds, repairs, and your words per request.

**Guardrails**

- Never optimize one number alone: fewer AI words is only a win if understanding holds.
- "Got it" is weak evidence (score 1). Restating, applying, and not re-asking are the strong signals.
- One loop is a modest sample. Trust a change only when it holds for 2 loops in a row; don't revert on a single noisy dip on a harder paper unless understanding or repairs also worsened.
- Some effort is healthy: the goal is understanding at reasonable cost, not zero cost.

## Turning patterns into rules

Only strong patterns become rules; everything else becomes a hypothesis to test. Six principles keep the profile honest:

1. **3+ episodes to make a rule.** A pattern seen in only 2 episodes goes under `## Still testing`, not into the active rules.
2. **Start from the contrast.** The differences between your best-recalled and worst-recalled episodes matter more than averages.
3. **Split by familiarity.** If a pattern holds for new subjects but not familiar ones, write two rules. That is the expertise reversal effect in practice.
4. **Measure length as new ideas, not words.** Write your limit as "at most N new ideas per reply", with word count as a secondary guide.
5. **Keep liking and learning apart.** When what you enjoy differs from what you remember, the rule follows what you remember. Your preference still applies wherever it costs nothing, such as tone.
6. **Write instructions, not traits — and don't duplicate other skills.** Record cross-session operational instructions tailored to this learner. When paired with `guided-explanation` and `research-tutor`, omit universal defaults already in `guided-explanation` and background already in `<KB>/learner/profile.md`, and send topic-specific snags to `<KB>/learner/stuck-points.md`.

## The "How to teach me" profile structure

This is the **structural layout** `teaching/current.md` grows into over several loops. Keep it under one page: a short profile gets followed, a long one gets skimmed.

**Important:** the brackets below are *slot descriptions only — never copy them as default rules*. Populate a section only when backed by 3+ observed episodes (or an explicit learner rule); omit empty sections. When paired with `guided-explanation` and `research-tutor`, skip `## My background` (use `<KB>/learner/profile.md`) and include only overrides or learner-specific additions.

```markdown
# How to teach me (vN)

## My background  <!-- omit when research-tutor's <KB>/learner/profile.md is present -->
- [fields known well / new to / analogy domains that reliably click]

## Before you explain
- [measured rules for framing the opening or clarifying the learner's goal]

## How much at once
- [measured chunking/symbol limits for new vs familiar subjects]

## How to explain
- [measured overrides for examples, derivation order, diagrams, or analogies]

## What loses me
- [observed triggers of repairs or drops across 3+ episodes]

## What makes it click
- [observed moves correlated with understanding = 2 / retention = 1]

## Checking I've got it
- [measured overrides for check questions or analogy verification]

## Editing / polish  <!-- optional; only if polish-mode patterns emerge -->
- [measured rules for document edits, kept separate from explain rules]

## Still testing
- [hypotheses seen in 2 episodes, or rules marked "on watch" after a single dip]
```

## Repeating the loop

A loop runs from `/teaching-loop` to `/teaching-loop break`. At break: the independent judge scores all loops
([references/judge.md](references/judge.md)), `scripts/score.py` validates the CSVs and computes E, `analysis.md` is written,
and the AI updates `teaching/current.md` by itself: at most 2 rule changes per loop, each needing a pattern in 3+ episodes,
with confirmed regressions reverted first. Changing at most 2 rules per loop is what makes the loop work: if E moves,
you know which change caused it. Short loops give few episodes, so trends become clear over several loops.

## References

These are standard works in learning science, listed from memory rather than looked up today. Check the details before citing them formally.

- Ausubel, D. P. (1968). *Educational Psychology: A Cognitive View.*
- Bjork, E. L., & Bjork, R. A. (2011). Making things hard on yourself, but in a good way: Creating desirable difficulties to enhance learning.
- Cepeda, N. J., et al. (2006). Distributed practice in verbal recall tasks. *Psychological Bulletin.*
- Chi, M. T. H., et al. (1994). Eliciting self-explanations improves understanding. *Cognitive Science.*
- Chi, M. T. H., & Wylie, R. (2014). The ICAP framework. *Educational Psychologist.*
- Cowan, N. (2001). The magical number 4 in short-term memory. *Behavioral and Brain Sciences.*
- Dunlosky, J., et al. (2013). Improving students' learning with effective learning techniques. *Psychological Science in the Public Interest.*
- Gick, M. L., & Holyoak, K. J. (1983). Schema induction and analogical transfer. *Cognitive Psychology.*
- Kalyuga, S., et al. (2003). The expertise reversal effect. *Educational Psychologist.*
- Loewenstein, G. (1994). The psychology of curiosity. *Psychological Bulletin.*
- Mayer, R. E. (2009). *Multimedia Learning* (2nd ed.).
- Paas, F. (1992). Training strategies for attaining transfer of problem-solving skill in statistics: A cognitive-load approach. *Journal of Educational Psychology.*
- Paas, F., & van Merriënboer, J. J. G. (1993). The efficiency of instructional conditions: An approach to combine mental effort and performance measures. *Human Factors.*
- Paivio, A. (1986). *Mental Representations: A Dual Coding Approach.*
- Pashler, H., et al. (2008). Learning styles: Concepts and evidence. *Psychological Science in the Public Interest.*
- Roediger, H. L., & Karpicke, J. D. (2006). Test-enhanced learning. *Psychological Science.*
- Schegloff, E. A., Jefferson, G., & Sacks, H. (1977). The preference for self-correction in the organization of repair in conversation. *Language.*
- Sweller, J. (1988). Cognitive load during problem solving. *Cognitive Science.*
- Sweller, J., & Cooper, G. A. (1985). The use of worked examples as a substitute for problem solving in learning algebra. *Cognition and Instruction.*
