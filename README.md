# Research Tutor & Guided Explanation Skills

Portable [Agent Skills](https://agentskills.io/specification) for paced, motivation-first teaching, tiered evidence-backed learner memory, and measured personal teaching rules. Designed for Antigravity, Claude Code, Cursor, OpenAI Codex, and Zotero (`llm-for-zotero`).

## Architecture

The three skills work together with zero duplication:

| Skill folder | Owns | Purpose |
|---|---|---|
| [`guided-explanation/`](guided-explanation/SKILL.md) | Teaching craft (stateless) | Motivation-first walk-throughs of concepts, derivations, proofs, or finished work: short intake, question-based road map, one claim per turn, active recall (prerequisite map, predict before reveal, explain back) |
| [`learner-memory/`](learner-memory/SKILL.md) | Learner state (stateful) | Tiered plain-text Markdown knowledge base (`<KB>`): **L0** (`ME.md` + `TOPICS.md`, always loaded for digests & sessions) → **L1** (`topics/<domain>.md` with subtopics, pitfalls, and reading tracks) → **L2** (`concepts/` + `papers/`), plus append-only `log/` and auto-generated `CATALOG.md` |
| [`teaching-loop/`](teaching-loop/SKILL.md) | Measured personal rules | Single source of truth for learner-specific teaching overrides and `## What loses me` in `<LOOP>/teaching/current.md`, calibrated from explain-only transcripts via an $O(1)$ blind anchor judge and baseline-anchored efficiency $E$ |

`learner-memory` knows *who* you are and *what* you know, `guided-explanation` shapes *one* explanation, and `teaching-loop` tunes *how* to teach you from measured sessions.

### Key design choices

- **Progressive disclosure ($O(1)$ reads at scale):** lightweight tasks (e.g., daily paper digests) read only L0 (`ME.md` + `TOPICS.md`, ~100 lines); tutoring drills into one L1 topic and only the target L2 cards.
- **Two speeds & evidence discipline:** during learning, capture quietly appends to `<KB>/log/YYYY-MM.md`; [`weekly-compile.md`](learner-memory/weekly-compile.md) compiles evidence upward (L2 → L1 → L0 → `CATALOG.md`). Mentioning or AI-summarizing a paper never marks it read; `"got it"` stays weak.
- **Explain-only, lightweight `teaching-loop`:** no local file required (just an optional `--topic`), no PDF or snapshot copying, no raw `.jsonl` bloat; the blind judge scores only the newly closed loop plus up to 2 calibration anchors ($O(1)$), and `score.py` anchors `E` to your baseline so historical loops never drift.
- **Private data stays outside the skill repo by default:** `<KB>` defaults to `~/.learner-memory/knowledge-base/` (`$LEARNER_MEMORY_KB`) and `<LOOP>` defaults to `~/.learner-memory/teaching-loop/` (`$TEACHING_LOOP_DIR`).

## Install

Clone this repository and symlink (or copy) the three skill folders into `~/.agents/skills/` (or your host's skill directory such as `~/.claude/skills/` or `~/.gemini/config/skills/`):

```bash
git clone https://github.com/Harrinive/research-tutor-skills.git
mkdir -p ~/.agents/skills
ln -sfn "$PWD/research-tutor-skills/guided-explanation" \
        "$PWD/research-tutor-skills/learner-memory" \
        "$PWD/research-tutor-skills/teaching-loop" \
        ~/.agents/skills/
```

## Quick start (`learner-memory`)

On your first session, `learner-memory` walks you through a short 4-question onboarding ([`references/onboarding.md`](learner-memory/references/onboarding.md)). You can also initialize manually:

```bash
# Default location: ~/.learner-memory/knowledge-base
python3 ~/.agents/skills/learner-memory/scripts/init_kb.py

# Or point to an Obsidian vault / private notes folder:
python3 ~/.agents/skills/learner-memory/scripts/init_kb.py --kb ~/Notes/learner-memory
export LEARNER_MEMORY_KB=~/Notes/learner-memory

# Rebuild CATALOG.md and verify links/caps anytime:
python3 ~/.agents/skills/learner-memory/scripts/build_catalog.py
python3 ~/.agents/skills/learner-memory/scripts/check_kb.py
```

**Optional weekly compile:** schedule a weekly task in your host (or ask `"compile my memory"` anytime) to run [`learner-memory/weekly-compile.md`](learner-memory/weekly-compile.md).

## Quick start (`teaching-loop`)

Run `/teaching-loop [topic]` for a calibration sprint (1–4 tutoring sessions), then say `/teaching-loop break`. The agent converts the session transcript directly to lightweight `transcript.md`, runs the blind anchor judge ([`teaching-loop/references/judge.md`](teaching-loop/references/judge.md)), computes baseline-anchored `E` ([`teaching-loop/references/metrics.md`](teaching-loop/references/metrics.md)), plots `teaching/progress.png`, and updates `teaching/current.md` (at most 2 empirical changes per loop).

## Optional companion

For physics topics, `guided-explanation` automatically integrates with `physics-language-principles` from [Harrinive/physics-paper-skills](https://github.com/Harrinive/physics-paper-skills) if installed.

## License

MIT — see [LICENSE](LICENSE).
