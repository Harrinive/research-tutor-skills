---
name: teaching-loop
description: >-
  Measured learner-specific teaching rules: maintains <LOOP>/teaching/current.md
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
(`<LOOP>/teaching/current.md`) that every teaching agent follows over
`guided-explanation` defaults, and tune it from measured tutoring sessions
rather than gut feel.

**Failure class this prevents:** teaching rules guessed once and never tested,
judged by how smooth a chat felt (fluency illusion) rather than by what the
learner understood and retained.

Best used as a **periodic calibration sprint** (e.g., 1 loop spanning 2–4
tutoring sessions whenever you want to test or refine rules), while
`current.md` is read quietly on every teaching session.

## Data location (`<LOOP>`)

Resolved by [scripts/paths.py](scripts/paths.py) in this order:

1. `$TEACHING_LOOP_DIR`, if set.
2. `<skill-dir>/loop-data/` if that directory already exists (private synced
   skill repos; raw `.jsonl` files are never copied in and are gitignored).
3. `~/.learner-memory/teaching-loop/` (default for shared installs).

```text
<LOOP>/
  state.json                      open loop number, topic, active conversation (relative paths)
  teaching/current.md             single source of truth: how to teach this learner
  teaching/versions/vN.md         frozen copies of every version
  teaching/changelog.md           every change with evidence and before -> after metrics
  teaching/progress.csv / .png    one row per loop + 8-panel chart
  loopN/loop.json                 loop metadata (topic, opened, closed, conversations, turns)
  loopN/conversations/<conv>/     transcript.md, meta.json
  loopN/self_review.md            agent's own 5-item rating
  loopN/episodes.csv review.csv   blind judge scores; episodes_scored.csv from score.py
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
  rules** in `<LOOP>/teaching/current.md` (overrides over `guided-explanation`,
  `## What loses me`, `## What makes it click`). Never duplicate universal
  defaults from `guided-explanation` or background facts from `learner-memory`.

## 1. Start: `/teaching-loop [topic]`

1. Run:
   ```bash
   python3 "<skill-dir>/scripts/comm.py" start --topic "<2-4 words>" --tool <claude|gemini|zotero|other>
   ```
   Pass `--conv-id <conversation-id>` (or `--transcript <path>`) whenever the
   host exposes it so transcript binding is exact. No local file is required.
   - No loop open: opens `loopN` and starts conversation `01_...`.
   - Loop already open: adds this conversation to the open loop (or continues
     the active conversation if the transcript source matches).
2. Read `<LOOP>/teaching/current.md` and follow it for the entire session.
3. Also load `learner-memory` (L0 → relevant L1/L2) and `guided-explanation`
   when walking through material; capture to `<KB>/log/YYYY-MM.md` as usual.
4. Say one short line (e.g., `"Loop N recording."`) and answer the learner.

## 2. During

- Follow `<LOOP>/teaching/current.md` over `guided-explanation` defaults.
- If the session ends without `"break"`, nothing is lost: the next `start`
  closes and converts the previous conversation automatically.

## 3. Break: `/teaching-loop break`

1. Write `<LOOP>/loopN/self_review.md` honestly (a low rating is useful data):

   | Item | Score |
   | --- | --- |
   | Clarity of explanations | 1-5 |
   | Fit to the learner's level | 1-5 |
   | Right amount at once | 1-5 |
   | Understood what the learner wanted | 1-5 |
   | Overall | 1-5 |
   | Learner's understanding, as you predict it | 0-2 |

2. Run `python3 "<skill-dir>/scripts/comm.py" break` (passing `--conv-id` or
   `--transcript` if not already bound, and `--turns N` only if needed). This
   converts the host log directly to `transcript.md` (deduplicating repeated
   events and merging split speaker blocks) without copying raw `.jsonl` files.
3. **Blind judge ($O(1)$ anchor protocol):** launch a fresh subagent (or fresh
   session) that has **never** seen `self_review.md`, `analysis.md`,
   `teaching/current.md`, or `<KB>`. Give it [references/judge.md](references/judge.md),
   all `loopN/conversations/*/transcript.md` for the **newly closed loop**, plus
   at most **two calibration anchor loops** (`loop0` and `loop{N-1}`, if they
   exist) to check rubric drift. It writes `loopN/episodes.csv` and
   `loopN/review.csv` (and reports anchor drift; only run a parallel per-loop
   recalibration if anchor drift exceeds 0.3 on understanding or 0.5 on review).
4. Run `python3 "<skill-dir>/scripts/score.py"`: validates judge CSVs, computes
   baseline-anchored `E` and raw metrics, writes `loopN/episodes_scored.csv`,
   updates `teaching/progress.csv`, and redraws `teaching/progress.png` (skips
   cleanly if `matplotlib` is absent).
5. Write `loopN/analysis.md`: scorecard, high- vs low-understanding contrast
   with verbatim quotes, self-review vs judge gap, and rule changes.
6. Run `learner-memory`'s [../learner-memory/weekly-compile.md](../learner-memory/weekly-compile.md)
   pass using this loop as extra evidence (`understanding = 2` is strong;
   `repairs` are negative signals).
7. Update `<LOOP>/teaching/current.md` directly (no approval needed), obeying:
   - **Scope:** cross-session, cross-domain operational rules only (no traits,
     no topic-specific snags, no `guided-explanation` universal defaults).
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
8. Tell the learner in ≤ 3 lines: what changed in `current.md`, the `E` /
   understanding trend, and point to `teaching/progress.png` (or `.csv`).

## Files

| Path | Holds |
|---|---|
| [references/judge.md](references/judge.md) | Blind judge prompt, $O(1)$ anchor calibration protocol, explain-only rubric, CSV schemas |
| [references/metrics.md](references/metrics.md) | Learning-science rationale, baseline-anchored `E` formula, rule-promotion policy, `current.md` layout, host transcript notes |
| [scripts/paths.py](scripts/paths.py) | Resolves `<LOOP>` and initializes `teaching/` from `templates/` |
| [scripts/comm.py](scripts/comm.py) | Opens/closes loops and converts transcripts cleanly without raw `.jsonl` bloat |
| [scripts/score.py](scripts/score.py) | Validates CSVs, computes baseline-anchored `E` and `progress.csv` |
| [scripts/plot_progress.py](scripts/plot_progress.py) | Plots 8 aligned diagnostic panels to `teaching/progress.png` |
| [templates/](templates/) | Baseline `current.md` and `changelog.md` |

## Anti-patterns

| Anti-pattern | Shape instead |
|---|---|
| Re-scoring every past loop in one context window on every break | Score new loop + up to 2 anchor loops ($O(1)$); parallel recalibrate only on drift |
| Changing > 2 empirical rules at once, or promoting from 1 episode | At most 2 changes per loop; 3+ episodes (2 episodes → `## Still testing`) |
| Duplicating `guided-explanation` defaults or `<KB>` facts in `current.md` | Keep `current.md` a lean one-page delta of personal operational rules |
| Treating `"got it"` as understanding, or optimizing word count alone | `"got it"` = 1; fewer words/terms count only when understanding holds |
| Copying raw `.jsonl` transcripts or PDFs into `loop-data/` | Convert directly to lightweight `transcript.md` |
| Writing learner traits (`"visual learner"`) | Write operational instructions (`"draw the causal diagram before algebra"`) |
