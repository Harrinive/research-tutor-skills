# Metrics, rules, and host recording

Operational reference for `teaching-loop` ([../SKILL.md](../SKILL.md)).

## Why these metrics (learning-science rationale)

One rule shapes everything: optimize for what the learner **understands and
retains**, not what feels smooth in the moment (fluency illusion).

| Signal | Cognitive principle | Operational consequence |
|---|---|---|
| Prior knowledge & expertise reversal | New ideas attach to existing schemas; step-by-step scaffolding helps novices but slows experts | Split rules by familiarity when patterns diverge |
| Working memory (~4 new chunks) & segmenting | Cognitive load scales with *new ideas per reply*, not just word count | Track `new_terms_per_reply` inside cost and on the chart alongside words |
| Worked examples & dual coding | Concrete examples and diagrams beat abstract definitions for unfamiliar concepts | Test whether concrete-first cuts `repairs` for this learner |
| Active learning (ICAP) & retrieval | Explaining back, predicting, and applying produce durable memory; `"got it"` does not | Require learner production for `understanding = 2`; never penalize learner word count |
| No "learning styles" myth | Empirical evidence does not support visual/auditory learner labels | Write operational moves tied to task structure, never personality traits |

## Communication efficiency `E` (baseline-anchored)

Adapted from Paas & van Merriënboer (1993), computed by
[../scripts/score.py](../scripts/score.py):

```text
value = mean(understanding / 2, retained)       # retained omitted when blank
cost  = mean(z(ai_words), z(rounds), z(repairs), z(new_terms_per_reply))
E     = (z(value) - z(cost)) / sqrt(2)
```

- **Baseline anchoring (no retroactive drift):** `z(x) = (x - μ_base) / σ_base`,
  where `(μ_base, σ_base)` are computed from the earliest loops holding the
  first ≥ 5 episodes (typically Loop 0, or Loops 0–1; if `σ_base == 0` for a
  component such as baseline `repairs = 0`, `σ_base` falls back to the frozen
  constant `1.0`—never a shifting pooled std—so historical scores stay fixed).
- Result: baseline sits at `E ≈ 0`, `E > 0` means more understanding/retention
  at lower cognitive/conversational cost than your baseline, and closing Loop 15
  never rewrites Loop 1–14's historical `E`.
- **Guardrails:** always read `E` together with the raw panels in
  `teaching/progress.png` (`understanding`, `retention`, `repairs_per_episode`,
  `new_terms_per_reply`, `ai_words_per_resolved`). Fewer words or terms is only
  a win if `understanding` holds.

## Turning patterns into rules (`teaching/rules.md`)

When distilling rules from recorded transcripts, apply **`prompt-editing`** if
installed; the core distillation principles below keep the skill self-contained:

1. **Contrast beats averages:** compare `understanding = 2 / repairs = 0`
   episodes against `understanding ≤ 1 / repairs ≥ 1` episodes.
2. **Generalize, don't patch phrases:** encode the underlying structural rule or
   failure class, not a one-off incident or swap list (`don't say X, say Y`).
   *Litmus test:* would this rule help on a different topic without edits? Use a
   concrete incident only sparingly as a brief example when abstraction alone is
   unclear.
3. **Bound every counter-rule (prevent over-correction):** state what a rule
   does *not* ask for, or split by mode/familiarity (e.g., quick research Q&A
   vs. dedicated paper walkthrough; new vs. familiar domain) so fixing one
   failure does not trigger its opposite.
4. **Check context before adding rules:** if a breakdown happened because the
   tutor lacked relevant `<KB>` background or a domain pitfall, fix `<KB>`
   instead of adding a cross-domain rule for a context-starved session.
5. **3+ episodes to promote; at most 2 empirical changes per loop:** 2-episode
   patterns go under `## Still testing`. Explicit `[stated YYYY-MM-DD]` learner
   rules do not count toward the 2-change cap.
6. **Keep liking and learning apart:** when comfort and retention disagree,
   follow retention; keep harmless style preferences wherever they cost nothing.
7. **Restructure to stay under one page:** merge, sharpen, or replace
   overlapping rules instead of appending paragraphs — a short rule file gets
   followed; a long one gets skimmed.

### Structural layout for `teaching/rules.md`

Slot guide only — **never copy placeholder text**; omit unearned sections:

```markdown
# How to teach me (vN)

## Before you explain
- [measured or [stated] rules for opening framing or clarifying goals]

## How much at once
- [measured chunking and new-symbol limits for new vs familiar domains]

## How to explain
- [measured overrides for examples, derivation order, diagrams, analogies]

## What loses me
- [cross-domain repair or drop triggers observed across 3+ episodes, or [stated]]

## What makes it click
- [moves correlated with understanding = 2 / retention = 1]

## Checking I've got it
- [overrides to guided-explanation's active-recall prompts]

## Still testing
- [2-episode hypotheses or rules marked "on watch" after a single dip]
```

## Host transcript detection (`scripts/session.py`)

| Host (`--tool`) | How `session.py` locates the transcript |
|---|---|
| `gemini` (Antigravity / CLI) | Pass `--conv-id <conversation-id>` (checks `~/.gemini/antigravity-cli/brain/` and `~/.gemini/antigravity/brain/`, or `$GEMINI_BRAIN` if set); otherwise falls back to newest touched in the last 10 min |
| `claude` (Claude Code) | Pass `--conv-id <session-id>` or `--transcript <path>`; otherwise falls back to newest `.jsonl` under `$CLAUDE_PROJECTS` (excluding `subagents/` and `*Zotero*`) touched in the last 10 min |
| `zotero` (`llm-for-zotero`) | Pass `--transcript <path>` or auto-detects newest `.jsonl` under `$CLAUDE_PROJECTS/*Zotero*` touched in the last 10 min |
| `other` | Save `transcript.md` with `## Me` / `## AI` headings inside the conversation folder, or pass `--transcript <jsonl>` at `break` |

`session.py` tracks concurrent active chats safely in `state.json`, converts
directly from each source log to `transcript.md` (deduplicating repeated host
user events and merging split consecutive same-speaker blocks), and never copies
raw multi-MB `.jsonl` logs into `<LOOP>`.
