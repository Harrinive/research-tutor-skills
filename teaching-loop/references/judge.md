# Blind judge packet

Pass this file to a **fresh subagent** (or fresh session) at
`/teaching-loop break`.

## Blindness boundary

**Read ONLY:**
- `<LOOP>/loopN/conversations/*/transcript.md` for the newly closed loop `loopN`.
- Optionally, at most **two frozen calibration anchors** (`loop0` and `loop{N-1}`
  transcripts + their existing `episodes.csv`/`judge.csv` *only after* you
  independently score one anchor conversation to check rubric drift — do **not**
  peek at existing anchor CSVs before scoring the anchor sample).

**Do NOT read or search for:**
- `self_review.md`, `analysis.md`
- `teaching/rules.md`, `teaching/changelog.md`, `teaching/progress.csv`
- Any file in `learner-memory`'s `<KB>`

## Splitting into episodes

An **episode** is one learner request ("explain X", "why does Y hold?"), from
the learner's opening message until they move on or drop it.

- Number every `## Me` / `## AI` block in `transcript.md` sequentially starting
  at `1`. Record inclusive `start_block` and `end_block`.
- Skip pure logistics turns (e.g., calibration status lines like `"Calibrating teaching rules ..."`, `"Loop 0 recording."`, `"break"`).

## Scoring rubric (explain-only)

| Column | Values | Definition |
|---|---|---|
| `new_terms` | integer ≥ 0 | Distinct concepts, symbols, or jargon terms the AI introduced for the first time in this episode |
| `repairs` | integer ≥ 0 | Learner turns fixing a breakdown (`"what do you mean"`, `"define X"`, `"too fast"`, `"start over"`, re-asking the same point) |
| `resolved` | `accepted` \| `partly` \| `dropped` | `accepted`: learner moved on satisfied; `partly`: partial progress; `dropped`: abandoned or gave up |
| `understanding` | `0` \| `1` \| `2` | `0` = confused or no sign; `1` = weak signal only (`"ok"`, `"got it"`, `"continue"`); `2` = real evidence: restated accurately, applied to a new case, predicted with valid reasoning, or asked a follow-up that builds correctly on the step |
| `retained` | `1` \| `0` \| blank | `1` if used correctly or not re-asked when the concept resurfaces in a later conversation; `0` if re-asked later; blank if it never resurfaced |
| `notes` | optional short text | Quote learner words when borderline; leave blank otherwise |

Do not invent evidence. Score conservatively when ambiguous and note why.

## Output files (inside `loopN/`)

Use standard RFC 4180 CSV (quote fields containing commas or quotes).

1. **`loopN/episodes.csv`** — exact header:
   ```csv
   conv,request,start_block,end_block,new_terms,repairs,resolved,understanding,retained,notes
   ```
   - `conv` **must** be the exact directory name under `loopN/conversations/`
     (e.g., `01_gemini_2026-12-10_surface-codes`), never a file path.
   - `resolved` must be lowercase `accepted`, `partly`, or `dropped`.

2. **`loopN/judge.csv`** — exact header:
   ```csv
   conv,overall
   ```
   - One row per conversation (same exact `conv` folder name), rating overall
     tutoring quality `1`–`5` (clarity, level fit, cognitive load, alignment).

3. **Anchor drift note (in your final reply, not in CSVs):** when `loop0` or
   `loop{N-1}` was provided as a calibration anchor, blindly re-score one anchor
   conversation, compare against its frozen CSV, and report mean delta in
   `understanding` and `overall` (`recalibration needed` if `|Δunderstanding| > 0.3`
   or `|Δoverall| > 0.5`). Do not overwrite frozen past loop CSVs unless asked
   to run a full recalibration.
