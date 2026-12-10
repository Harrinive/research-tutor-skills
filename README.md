# Research Tutor & Guided Explanation Skills

Portable [Agent Skills](https://agentskills.io/specification) for paced, motivation-first teaching and persistent, evidence-backed learner memory while reading research papers or learning new technical fields. Designed for Cursor, Claude Code, OpenAI Codex, Antigravity, and Zotero (`llm-for-zotero`).

## Architecture

The two skills have a clean division of labor — use **`guided-explanation`** standalone, or pair it with **`research-tutor`** so every session remembers what you already know:

| Skill folder | Owns | Purpose |
|---|---|---|
| [`guided-explanation/`](guided-explanation/SKILL.md) | Teaching method (stateless) | Motivation-first walk-throughs of concepts, derivations, proofs, or finished work: short intake, question-based road map, one claim per turn, nothing undefined |
| [`research-tutor/`](research-tutor/SKILL.md) | Learner memory (stateful) | Plain-text Markdown knowledge base (`<KB>`) of your profile, teaching preferences, per-paper progress, reading series, concept levels, sticking points, and append-only session logs |
| [`teaching-loop/`](teaching-loop/SKILL.md) | Teaching rules, measured (optional) | Records tutoring sessions on one document, has an independent judge score each request, computes a communication-efficiency score E per loop, and rewrites a one-page "How to teach me" file from that evidence (at most two rule changes per loop, reverted if E drops) |

`research-tutor` knows *what* you know, `guided-explanation` shapes *one* explanation, and `teaching-loop` tests *which* teaching rules actually work for you and keeps them in `teaching/current.md`, which `teaching-preferences.md` then points to.

### Key ideas in `research-tutor`

- **Two speeds:** during reading, capture only appends short entries to `<KB>/log/YYYY-MM.md`; a separate weekly (or on-demand) pass ([`weekly-organizing.md`](research-tutor/weekly-organizing.md)) updates paper files, concept levels, sticking points, and `INDEX.md`.
- **Evidence over optimism:** a paper mentioned or AI-summarized stays `queued`; "got it" or "continue" is a weak signal (at most `exposed`); moving up to `working` or `fluent` requires evidence of active use.
- **Make the learner produce:** configurable defaults ask for a prerequisite map before a new paper, a quick prediction before key results, and an explain-back after finishing (`"skip"` always ends any prompt).
- **Obsidian-friendly & private by default:** your personal knowledge base lives outside this repository (default `~/.research-tutor/knowledge-base/`, or anywhere via `$RESEARCH_TUTOR_KB`), so `git pull` updates never conflict with your notes.
- **Optional Zotero integration:** [`references/zotero.md`](research-tutor/references/zotero.md) adds PDF highlight/underline anchoring, clickable quotes, and an inbox fallback when reading inside `llm-for-zotero`.

## Install

Clone this repository and symlink (or copy) either or both skill folders into `~/.agents/skills/` (or your host's skill directory such as `~/.claude/skills/` or `~/.cursor/skills/`):

```bash
git clone https://github.com/Harrinive/research-tutor-skills.git
mkdir -p ~/.agents/skills
ln -sfn "$PWD/research-tutor-skills/guided-explanation" "$PWD/research-tutor-skills/research-tutor" ~/.agents/skills/
# optional: the measured teaching loop
ln -sfn "$PWD/research-tutor-skills/teaching-loop" ~/.agents/skills/
```

## Quick start (`research-tutor`)

On your first session, `research-tutor` automatically walks you through a short 4–5 question onboarding ([`references/onboarding.md`](research-tutor/references/onboarding.md)) and initializes your knowledge base. You can also initialize it manually beforehand:

```bash
# Default location: ~/.research-tutor/knowledge-base
python3 ~/.agents/skills/research-tutor/scripts/init_knowledge_base.py

# Or point to an Obsidian vault / private notes folder:
python3 ~/.agents/skills/research-tutor/scripts/init_knowledge_base.py --kb ~/Notes/research-tutor-kb
export RESEARCH_TUTOR_KB=~/Notes/research-tutor-kb

# Verify structure and links anytime:
python3 ~/.agents/skills/research-tutor/scripts/check_knowledge_base.py
```

**Optional weekly routine:** to keep the structured knowledge base in sync with your appended session logs automatically, set up a weekly scheduled task in your host (Claude, Cursor, Antigravity, or cron) with a prompt like `"Run the research-tutor weekly organizing pass (research-tutor/weekly-organizing.md)."` You can also ask `"organize my knowledge base"` on demand anytime.

## Quick start (`teaching-loop`, optional)

Invoke `/teaching-loop` with the PDF or note you are studying, chat as usual over one or more sessions, then say `/teaching-loop break`. The agent scores the loop with an independent judge, plots progress, and updates `teaching/current.md`. Data lives in `$TEACHING_LOOP_DIR` (default `~/.research-tutor/teaching-loop/`), outside this repository. The method and metrics are in [`teaching-loop/teach-me-framework.md`](teaching-loop/teach-me-framework.md).

## Optional companion

For physics topics, `guided-explanation` automatically integrates with `physics-language-principles` from [Harrinive/physics-paper-skills](https://github.com/Harrinive/physics-paper-skills) if installed.

## License

MIT — see [LICENSE](LICENSE).
