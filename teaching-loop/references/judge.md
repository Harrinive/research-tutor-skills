# Independent judge packet

Pass this file to a **fresh subagent** (or fresh session) at `/teaching-loop break`.
The judge scores **every loop** on the same rubric so scores stay comparable across loops.

## Blindness boundary and inputs

**Read only:**
- `<LOOP>/loopN/conversations/*/transcript.md` (all loops)
- `<LOOP>/loopN/initial/*` and `<LOOP>/loopN/final/*` (all loops — needed for `kept_ratio` on `polish` episodes and for `what_i_know.*` evidence on `explain` episodes)

**Do NOT read or look for:**
- `self_review.md`
- `analysis.md`
- `teaching/current.md`, `teaching/changelog.md`, or `teaching/progress.csv`
- Any file in `research-tutor`'s `<KB>`

## Splitting into episodes and choosing `mode`

An **episode** is one learner request, from the learner's opening message until they move on or drop it.

- Number every `## Me` / `## AI` block in `transcript.md` sequentially starting at `1`. Record `start_block` and `end_block` (inclusive).
- Choose `mode` per episode:
  - **`explain`** — the learner asks to understand a concept, derivation, symbol, result, or motivation.
  - **`polish`** — the learner asks the AI to draft, rewrite, tighten, or edit text/LaTeX in the focus document.
  - **Mixed request tie-breaker:** if an episode clearly splits into explanation then editing, record two episodes; if intertwined in one exchange, pick whichever was the learner's primary goal.

## Scoring rubric

| Column | Applies to | Values | Definition |
|---|---|---|---|
| `new_terms` | all | integer >= 0 | Distinct concepts or symbols the AI introduced for the first time in this episode |
| `repairs` | all | integer >= 0 | Learner turns fixing a breakdown ("what do you mean", "no, I meant", "simpler", re-asking the same point) |
| `resolved` | all | `accepted` \| `partly` \| `dropped` | `accepted`: learner moved on satisfied; `partly`: partial progress; `dropped`: gave up or abandoned |
| `understanding` | `explain` only (blank for `polish`) | `0` \| `1` \| `2` | `0` = confused or no sign; `1` = weak signal only ("ok", "got it", "continue"); `2` = real evidence: restated correctly, applied it, asked a next question building on it, or wrote it accurately in `final/what_i_know.*` |
| `retained` | `explain` only (blank for `polish`) | `1` \| `0` \| blank | `1` if not re-asked in a later conversation (or used correctly later / in `final/what_i_know.*`); `0` if re-asked later; blank if the concept never came up again |
| `kept_ratio` | `polish` only (blank for `explain`) | `0.0`–`1.0` \| blank | Share of the AI's proposed text that survives in `loopN/final/` compared with `loopN/initial/`; blank if `initial/` or `final/` has no matching document |
| `notes` | optional | short text | Quote the learner's words when a score is borderline; leave blank otherwise |

Do not invent evidence. If a transcript is ambiguous, score conservatively and note why in `notes`.

## Exact output files

Write two CSV files inside each `loopN/` folder. Quote any field containing a comma or quote (standard RFC 4180 CSV).

1. **`loopN/episodes.csv`** — exact header:
   ```csv
   conv,request,mode,start_block,end_block,new_terms,repairs,resolved,understanding,retained,kept_ratio,notes
   ```
   - `conv` **must** be the exact conversation directory name under `loopN/conversations/` (for example, `01_claude_2026-12-10_floquet`), never a file path or `transcript.md`.
   - `mode` must be lowercase `explain` or `polish`; `resolved` must be lowercase `accepted`, `partly`, or `dropped`.

2. **`loopN/review.csv`** — exact header:
   ```csv
   conv,overall
   ```
   - One row per conversation (same exact `conv` folder name), rating overall tutoring quality `1`–`5` (clarity, fit to the learner's level, right amount at once, understood the request).
