# Teach Me How I Learn: A Science-Based Framework

## Overview

The output is a one-page "How to teach me" profile that every teaching agent follows whenever you ask to understand something. The profile comes from your recorded tutoring conversations (Claude Code, Gemini/Antigravity, or any agent), which an AI reads through the lens of learning science. It answers three questions: how you ask, how much text you can take in at once, and how to explain new ideas using your background.

The framework runs as a loop. You work as usual with /teaching-loop; every conversation is recorded;
at /teaching-loop break an independent AI judge scores all loops, and at most 2 teaching rules change.

```
 1. Start              -->  2. Chat             -->  3. Break                -->  4. Update rules
 /teaching-loop + PDF       sessions recorded       final copies, judge,         at most 2 changes to
 initial/ copy, rules       into the loop           score.py, analysis           teaching/current.md, by the AI
      ^                                                                                 |
      +------------------------------ next /teaching-loop: new loop -------------------+
```

teaching/current.md is what you keep; the rest keeps it accurate.

One design rule shapes everything: the profile aims for what makes you **remember and use** an idea later, not what feels smooth in the moment. Research shows those two often differ, so the framework looks for real evidence of understanding (restating, applying, not re-asking), not just "got it".

## What the analysis reads and writes

The files are laid out in [SKILL.md](SKILL.md#data-location-loop). For each loop, the AI uses them like this:

| Input (per conversation folder) | What the AI gets from it |
| --- | --- |
| initial/ vs final/ note | What changed in the note, and how much of the AI's text survived (kept ratio) |
| initial/ vs final/ what_i_know | What you wrote in your own words during the loop |
| transcript.md | Requests, rounds to acceptance, follow-ups and repairs, words read, corrections |
| loopN/self_review.md | The AI's own rating, compared with an independent reviewer's rating of the same transcript |

| Output | Where |
| --- | --- |
| Scorecard, patterns, evidence | loopN/analysis.md |
| Episode scores | loopN/episodes.csv, review.csv (judge); episodes_scored.csv (score.py) |
| One row of metrics per loop | teaching/progress.csv and progress.png (score.py) |
| Rule changes (at most 2 per loop) | teaching/current.md, with the reason in teaching/changelog.md |

Loop 0 runs with no teaching rules, so it is the baseline: it produces the first real teaching/current.md.

## The science behind it

Ten well-supported findings shape the framework. Eight map to the three questions (how you ask, how much you can take in, your background). The last two cover how to check that learning actually lasted.

| Lens | Principle | What research shows | What it means for your profile |
| --- | --- | --- | --- |
| Background | Prior knowledge (Ausubel; schema theory) | What you already know predicts what you learn next better than anything else. New ideas stick when they attach to existing ones. | Explain new ideas through analogies from fields you know. Skip what you already know. |
| Background | Expertise reversal (Kalyuga et al., 2003) | Step-by-step guidance helps beginners but slows down, and can even hurt, people who know the area. | One setting can't fit everything. The profile has rules for new areas and different rules for familiar ones. |
| Length | Working memory limits (Cowan, 2001; Sweller's cognitive load theory) | People can juggle only about 4 new pieces at once. Extra detail crowds out the main idea. | Count new ideas per reply, not just words. A long reply about familiar things can be easy; a short one with 6 new terms can be too much. |
| Length | Segmenting and signaling (Mayer) | People learn more when material comes in parts they control, with key points marked. | Give the core answer first, then offer more depth instead of sending everything at once. |
| Length | Worked and concrete examples (Sweller & Cooper, 1985; Gick & Holyoak, 1983) | Beginners learn faster from worked examples. Using the idea in a new situation needs 2+ varied examples plus the general rule. | Pair every abstract idea with an example. For skills you want to use, give 2 different examples. |
| Length | Dual coding (Paivio; Mayer) | Words plus a relevant diagram beat words alone for almost everyone. | Use a diagram for processes, structures and comparisons. |
| Asking | Active learning (Chi & Wylie's ICAP, 2014; Chi's self-explanation, 1994) | Putting an idea into your own words or applying it teaches more than reading. | Your follow-up questions show how you think. The profile invites you to explain back or try an example. |
| Asking | Curiosity gap (Loewenstein, 1994) | Attention rises when the gap between what you know and want to know is clear and specific. | Start from your actual question, not from a textbook-style introduction. |
| Recall | Retrieval and spacing (Roediger & Karpicke, 2006; Cepeda et al., 2006; Dunlosky et al., 2013) | Recalling information beats rereading it. Reviews spread over days beat cramming. | Short recall checks, plus an optional review a few days later. |
| Recall | Fluency illusion (Bjork & Bjork, 2011) | Smooth, easy explanations feel like learning but often don't last. | Judge rules by what you remember later, not by how good the chat felt. |

**A myth the framework avoids:** "learning styles" (visual, auditory, reading learners). Reviews such as Pashler et al. (2008) found no good evidence that matching teaching to a preferred style improves learning. The profile records your preferences, but the content decides the format: a process gets a diagram because processes are easier to see, not because you are a "visual learner."

## Recording

`/teaching-loop` with a file opens a loop and copies the file and what_i_know (initial/); every chat session
on that file is recorded as a conversation in the loop. `/teaching-loop break` copies the final file and
what_i_know (final/) and closes the loop. You don't rate or approve anything (see [references/recording.md](references/recording.md)).

## Metrics

All metrics are read from the transcripts and file copies by an independent AI judge (a fresh agent that
has not seen the self-reviews), plus counts done by tools/score.py. At every loop close the judge
re-scores ALL loops with this same rubric, so loops stay comparable even if the judge drifts.

**Episode** = one request ("explain X" or "change Y"), from your message until you move on.
The judge marks where it starts and ends (transcript block numbers) and whether it is explain or polish.

| | Metric | Source | Definition |
| --- | --- | --- | --- |
| Cost | AI words | counted | Words in the AI's replies within the episode |
| | Rounds | counted | AI replies within the episode |
| | Your words | counted | Words you wrote within the episode |
| | New terms | judged | Concepts the AI introduced for the first time in the episode |
| | Repairs | judged | Your messages that fix a breakdown: "what do you mean", "no, I meant", "simpler", asking again |
| Value | Resolved | judged | accepted (you moved on satisfied), partly, dropped (gave up or changed topic) |
| | Understanding (explain) | judged | 0 = confused or no sign; 1 = only "ok / got it"; 2 = real evidence: you restated it correctly, applied it, or asked a next question that builds on it |
| | Retained (explain) | judged | 1 if you did not re-ask this concept in a later conversation (or used it correctly), 0 if you re-asked it; blank if it never came up again |
| | Kept ratio (polish) | judged from initial/final | Share of the AI's new text that survives in the file at the end of the loop |

**Communication efficiency E** (adapted from Paas & van Merriënboer, 1993):

```
value = mean(understanding / 2, retained)          for explain episodes
value = mean(resolved score, kept ratio)           for polish episodes   (accepted 1, partly 0.5, dropped 0)
cost  = mean(z(AI words), z(rounds), z(repairs))
E     = (z(value) - z(cost)) / sqrt(2)
```

z = distance from your average across ALL episodes of ALL loops, in standard deviations. E > 0 means more
value for less cost than usual. E is a composite, so the chart also shows its plain parts: AI words per
resolved request, understanding, retention, rounds, repairs and your words per request.

**Guardrails**

- Never optimize one number alone: fewer AI words is only a win if understanding holds.
- "Got it" is weak evidence (score 1). Restating, applying, and not re-asking are the strong signals.
- One loop is a modest sample. Trust a change only when it holds for 2 loops in a row.
- Some effort is healthy: the goal is understanding at reasonable cost, not zero cost.

**Judge prompt** (the subagent gets this, the Metrics section above, and the transcripts):

```markdown
You are an independent judge. You have not seen the AI's self-reviews and must not look for them.
For every transcript.md in every loop folder:
1. Split the conversation into episodes (one request each). Record start_block and end_block
   (blocks are the "## Me" / "## AI" sections, numbered from 1) and mode (explain or polish).
2. For each episode fill: new_terms, repairs, resolved, understanding (explain only),
   retained (explain only: check later conversations for re-asks), kept_ratio (polish only: compare the
   AI's new text with the loop's final/ note).
3. Write loopN/episodes.csv with columns:
   conv,request,mode,start_block,end_block,new_terms,repairs,resolved,understanding,retained,kept_ratio
4. Rate each conversation overall 1-5 (clarity, fit to the user's level, right amount at once,
   understood the request) in loopN/review.csv: conv,overall
Quote the user's words in a short notes column if a score is borderline. Do not invent.
```

## Turning patterns into rules

Only strong patterns become rules; everything else becomes a hypothesis to test. Six rules keep the profile honest:

1. **3+ chats to make a rule.** A pattern seen in 2 chats goes on a "to test" list, not into the profile.
2. **Start from the contrast.** The differences between your best-recalled and worst-recalled chats matter more than averages.
3. **Split by familiarity.** If a pattern holds for new subjects but not familiar ones, write two rules. That is the expertise reversal effect in practice.
4. **Measure length as new ideas, not words.** Write your limit as "at most N new ideas per reply", with word count as a secondary guide.
5. **Keep liking and learning apart.** When what you enjoy differs from what you remember, the rule follows what you remember. Your preference still applies wherever it costs nothing, such as tone.
6. **Write instructions, not traits.** "Give one concrete example before the definition" is usable. "I'm a hands-on learner" is not.

## The "How to teach me" profile

This is the shape of teaching/current.md once loop 0 has been analyzed. Every agent reads it. Keep it under one page: a short profile gets followed, a long one gets skimmed.

```markdown
# How to teach me (vN)

## My background
- I know well: [fields]
- I'm new to: [fields]
- Analogies that work for me come from: [hobbies, job, everyday life]

## Before you explain
- If my goal is unclear (quick fact, understand, or be able to do), ask one short question first.
- Start from my exact question, not a general introduction.

## How much at once
- New subjects: at most [N] new ideas per reply, about [X] words. Core answer first, then offer more depth.
- Familiar subjects: skip the basics and go straight to [details, edge cases, trade-offs].
- Define a new term the first time you use it, in plain words.

## How to explain
- Start with [a concrete example / the big picture / an analogy], then give the general rule.
- For anything I want to use, give 2 different examples.
- Draw a diagram for processes, structures and comparisons.

## What loses me
- [e.g. jargon before an example, long lists, several new terms in one sentence]

## What makes it click
- [e.g. comparison to something I know, a worked example, "why it matters" first]

## Checking I've got it
- For concepts, end with one short question I can answer in my own words. Skip this for quick facts.
- If I say "so it's like...", tell me exactly what's right and what's off.

## Still testing
- [patterns seen in only 2 chats]
```

## Repeating the loop

A loop runs from /teaching-loop to /teaching-loop break. At break: the independent judge scores all loops,
score.py computes E, analysis.md is written, and the AI updates teaching/current.md by itself:
at most 2 rule changes, each needing a pattern in 3+ episodes, and the last change is reverted if E dropped.
Changing only 2 rules per loop is what makes the loop work: if E moves, you know which change caused it.
Short loops give few episodes, so trends become clear over several loops.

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
