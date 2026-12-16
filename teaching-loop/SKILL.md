---
name: teaching-loop
description: >-
  Measured learner-specific teaching rules: maintains <LOOP>/teaching/rules.md
  as the single source of truth for how to teach this learner, tuned from
  recorded tutoring sessions via a blind independent judge, baseline-anchored
  efficiency E, and bounded updates (at most 2 rule changes per loop, reverted
  on confirmed regression). Use when invoking /teaching-loop (with an optional
  topic), saying "/teaching-loop break", or tuning how tutoring works for you.
  Pairs with learner-memory (who you are and what you know) and
  guided-explanation (general teaching craft).
---

# Teaching loop

**Role:** own *how to teach this learner* — maintain one short rule file
(`<LOOP>/teaching/rules.md`) that every teaching agent follows over
`guided-explanation` defaults, and tune it from measured tutoring sessions
rather than gut feel.

**Failure class this prevents:** teaching rules guessed once and never tested,
judged by how smooth a chat felt (fluency illusion) rather than by what the
learner understood and retained.

Best used as a **periodic calibration sprint** (e.g., 1 loop spanning 2–4
tutoring sessions whenever you want to test or refine rules), while
`rules.md` is read quietly on every teaching session.

## Data location (`<LOOP>`)

Resolved by [scripts/paths.py](scripts/paths.py) in this order:

1. `--loop-dir PATH` (CLI scripts).
2. `$TEACHING_LOOP_DIR`, if set.
3. `<skill-dir>/loop-data/` if that directory already exists (private synced
   skill repos; raw `.jsonl` files are never copied in and are gitignored).
4. `~/.learner-memory/teaching-loop/` (default for shared installs).

```text
<LOOP>/
  state.json                      open loop number, topic, active conversations (relative paths)
  teaching/rules.md               single source of truth: how to teach this learner
  teaching/versions/vN.md         frozen copies of every version
  teaching/changelog.md           every change with evidence and before -> after metrics
  teaching/progress.csv / .png    one row per loop + 8-panel chart
  loopN/loop.json                 loop metadata (topic, opened, closed, conversations, learner_turns)
  loopN/conversations/<conv>/     transcript.md, meta.json
  loopN/self_review.md            agent's own 5-item rating (matching judge.csv conversation scope)
  loopN/episodes.csv judge.csv    blind judge scores; episodes_scored.csv from score.py
  loopN/analysis.md               scorecard, patterns with quotes, self vs judge gap, changes
```

## Division of labor (zero overlap)

- **`guided-explanation`** ([../guided-explanation/SKILL.md](../guided-explanation/SKILL.md))
  owns general teaching craft (motivation-first, road maps, active recall).
- **`learner-memory`** ([../learner-memory/SKILL.md](../learner-memory/SKILL.md))
  owns *who the learner is and what they know* (`ME.md`, `TOPICS.md`, `topics/`,
  `concepts/`, `papers/`, `log/`). Topic-specific misconceptions live on their
  `topics/` or `concepts/` node, not here.
- **`teaching-loop`** (this) owns **all learner-specific, cross-domain teaching
  rules** in `<LOOP>/teaching/rules.md` (overrides over `guided-explanation`,
  `## What loses me`, `## What makes it click`). Never duplicate universal
  defaults from `guided-explanation` or background facts from `learner-memory`.

## 1. Start: `/teaching-loop [topic]`

1. Run:
   ```bash
   python3 "<skill-dir>/scripts/session.py" start --topic "<2-4 words>" --tool <claude|gemini|zotero|other>
   ```
   Pass `--conv-id <conversation-id>` (or `--transcript <path>`) whenever the
   host exposes it so transcript binding is exact. No local file is required.
   - No loop open: opens `loopN` and starts conversation `01_...`.
   - Loop already open: adds this chat as an active conversation in the open
     loop (concurrent chats record safely side-by-side without cutting each
     other off), or continues it if the transcript source already matches.
2. Read `<LOOP>/teaching/rules.md` and follow it for the entire session.
3. Also load `learner-memory` (L0 → relevant L1/L2) and `guided-explanation`
   when walking through material; capture to `<KB>/log/YYYY-MM.md` as usual.
4. Echo the plain-English `Status:` line printed by `session.py` (do not add
   internal loop numbers or file paths), then answer the learner.

## 2. During

- Follow `<LOOP>/teaching/rules.md` over `guided-explanation` defaults.
- **Stay quiet about internals:** never expose internal filenames, skill names,
  or calibration jargon in normal conversation unless the learner asks how the
  system works. Refer to preferences in plain words (e.g., *"your teaching
  preferences"*).
- If a session ends without `"break"`, nothing is lost: `/teaching-loop break`
  closes and converts every active conversation in the loop automatically.

## 3. Break: `/teaching-loop break`

1. Run `python3 "<skill-dir>/scripts/session.py" break` (passing `--conv-id` or
   `--transcript` if not already bound, and `--turns N` only if needed). This
   closes all active conversations in the loop and converts each host log
   directly to `transcript.md` (deduplicating repeated events and merging split
   speaker blocks) without copying raw `.jsonl` files.
2. Write `<LOOP>/loopN/self_review.md` honestly **before** launching the blind
   judge (a low rating is useful data). Read **all**
   `loopN/conversations/*/transcript.md` in the loop first so your self-review
   covers the same conversations as `judge.csv` (include one `Overall` row per
   conversation, or write per-conversation `self_review.md` files):

   | Item | Score |
   | --- | --- |
   | Clarity of explanations | 1-5 |
   | Fit to the learner's level | 1-5 |
   | Right amount at once | 1-5 |
   | Understood what the learner wanted | 1-5 |
   | Overall (`<conv>`) | 1-5 |
   | Learner's understanding, as you predict it | 0-2 |

3. **Blind judge ($O(1)$ anchor protocol):** launch a fresh subagent (or fresh
   session) that has **never** seen `self_review.md`, `analysis.md`,
   `teaching/rules.md`, or `<KB>`. Give it [references/judge.md](references/judge.md),
   all `loopN/conversations/*/transcript.md` for the **newly closed loop**, plus
   at most **two calibration anchor loops** (`loop0` and `loop{N-1}`, if they
   exist) to check rubric drift. It writes `loopN/episodes.csv` and
   `loopN/judge.csv` (and reports anchor drift; only run a parallel per-loop
   recalibration if anchor drift exceeds 0.3 on understanding or 0.5 on judge
   overall).
4. Run `python3 "<skill-dir>/scripts/score.py"`: validates judge CSVs, computes
   baseline-anchored `E` and raw metrics, writes `loopN/episodes_scored.csv`,
   updates `teaching/progress.csv`, checks `rules.md` length/version/changelog
   health, and redraws `teaching/progress.png` (skips cleanly if `matplotlib`
   is absent).
5. Write `loopN/analysis.md`: scorecard, high- vs low-understanding contrast
   with verbatim quotes, self-review vs judge gap, and rule changes.
6. Run `learner-memory`'s [../learner-memory/weekly-compile.md](../learner-memory/weekly-compile.md)
   pass using this loop as extra evidence (`understanding = 2` is strong;
   `repairs` are negative signals).
7. Update `<LOOP>/teaching/rules.md` directly (no approval needed). When
   distilling rules from transcripts, follow **`prompt-editing`** if installed
   (and the distillation rules in [references/metrics.md](references/metrics.md)),
   obeying:
   - **Scope:** cross-session, cross-domain operational rules only (no traits,
     no topic-specific snags, no `guided-explanation` universal defaults).
   - **General, bounded, concise:** encode the general failure class (litmus
     test: helps on a different topic without modification), bound each
     counter-rule (state what it does *not* ask for, or split by mode /
     familiarity) to avoid over-correction, and restructure rather than
     appending so `rules.md` stays under one page. If a breakdown came from
     missing `<KB>` context rather than a missing rule, fix `<KB>` instead.
   - **At most 2 rule changes per loop**, so each change's effect stays
     identifiable. Leave unearned sections empty.
   - **3+ episodes across loops to promote a rule**; 2-episode patterns go under
     `## Still testing`.
   - **Bounded revert:** revert first if `E` dropped **and** understanding or
     repairs worsened on comparable episodes; if `E` dipped slightly on one
     harder loop without worse repairs/understanding, mark `on watch` and revert
     if it drops again next loop.
   - **Explicit learner rules (`[stated]`):** add directly as `[stated YYYY-MM-DD]`
     without counting toward the 2-change cap.
   - Save frozen snapshot `teaching/versions/vN.md` and log every change with
     evidence and metrics in `teaching/changelog.md`.
8. Tell the learner in ≤ 3 plain-English lines: what changed in their teaching
   rules (e.g., `v1 → v2`, or no change), whether understanding and efficiency
   improved vs. baseline, and link to the progress chart (avoid quoting internal
   filenames or raw column names unless asked).

## Files

| Path | Holds |
|---|---|
| [references/judge.md](references/judge.md) | Blind judge prompt, $O(1)$ anchor calibration protocol, explain-only rubric, CSV schemas |
| [references/metrics.md](references/metrics.md) | Learning-science rationale, baseline-anchored `E` formula, rule-promotion policy, `rules.md` layout, host transcript notes |
| [scripts/paths.py](scripts/paths.py) | Resolves `<LOOP>` (`--loop-dir`, `$TEACHING_LOOP_DIR`, local, or default) and initializes `teaching/` from `templates/` |
| [scripts/session.py](scripts/session.py) | Opens/closes loops (including concurrent chats), prints status read-only, and converts transcripts cleanly without raw `.jsonl` bloat |
| [scripts/score.py](scripts/score.py) | Validates judge CSVs, computes frozen baseline-anchored `E`, checks `rules.md` health, and writes `progress.csv` |
| [scripts/plot_progress.py](scripts/plot_progress.py) | Plots 8 aligned diagnostic panels to `teaching/progress.png` |
| [templates/](templates/) | Baseline `rules.md` and `changelog.md` |
| [../learner-memory/scripts/validate_suite.py](../learner-memory/scripts/validate_suite.py) | Shared static & end-to-end smoke test suite for `guided-explanation`, `learner-memory`, and `teaching-loop` |

## Anti-patterns

| Anti-pattern | Shape instead |
|---|---|
| Re-scoring every past loop in one context window on every break | Score new loop + up to 2 anchor loops ($O(1)$); parallel recalibrate only on drift |
| Changing > 2 empirical rules at once, or promoting from 1 episode | At most 2 changes per loop; 3+ episodes (2 episodes → `## Still testing`) |
| Duplicating `guided-explanation` defaults or `<KB>` facts in `rules.md` | Keep `rules.md` a lean one-page delta of personal operational rules |
| Exposing internal filenames, skill names, or loop jargon in normal chat | Echo `session.py`'s plain-English `Status:` line on start and keep internals silent unless asked |
| Phrase whack-a-mole or unbounded counter-rules in `rules.md` | Generalize to the failure class, bound what the rule does not ask for, and restructure to stay ≤ 1 page |
| Treating `"got it"` as understanding, or optimizing word count alone | `"got it"` = 1; fewer words/terms count only when understanding holds |
| Copying raw `.jsonl` transcripts or PDFs into `loop-data/` | Convert directly to lightweight `transcript.md` |
| Writing learner traits (`"visual learner"`) | Write operational instructions (`"draw the causal diagram before algebra"`) |
