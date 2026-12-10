# Recording: what is stored, when, and per host

The learner invokes `/teaching-loop` with a file (e.g. `/teaching-loop notes/main.pdf`). The skill loads
`<LOOP>/teaching/current.md` and records the conversation.

`<LOOP>` resolves in order: `$TEACHING_LOOP_DIR`, then `<skill-dir>/loop-data/` (if it already exists, for
private synced skill repos), otherwise `~/.research-tutor/teaching-loop/`. Layout: see
[../SKILL.md](../SKILL.md#data-location-loop).

## What happens when

| The learner does | Behind the scenes |
| --- | --- |
| Invokes `/teaching-loop` with a file | A loop opens (if none is open): `initial/` copy. This conversation starts recording. The agent loads `current.md`. |
| Chats as usual, over one or many sessions | Each session is a conversation in the loop; a new session on the same file continues it. |
| Says `"/teaching-loop break"` | `final/` copy, transcript saved, self-review, independent judge ([judge.md](judge.md)), `score.py`, `analysis.md`, `current.md` updated (at most 2 rules), short note to the learner. |
| Invokes `/teaching-loop` again | Loop N+1 opens with the new rules. |

## Transcripts by host

| Host | How the transcript is found |
| --- | --- |
| Claude Code | `comm.py start` remembers the newest session file under `~/.claude/projects/` (touched in the last 10 minutes); `break` converts it. Override the folder with `$CLAUDE_PROJECTS`. |
| Gemini / Antigravity | Start with `--tool gemini`. `comm.py` finds the newest `~/.gemini/antigravity/brain/*/.system_generated/logs/transcript_full.jsonl` (override with `$GEMINI_BRAIN`); re-running `start` in the same session continues the open conversation. Pass `--turns N` at `break` if the count is off. |
| Anything else | Start with `--tool other`, save the chat as `transcript.md` in the conversation folder with `## Me` / `## AI` headings, and break with `--transcript <file>` or `--turns N`. |

A loop is short (one focus file, a few sessions), so a trend needs several loops. Trust a change only when
it holds for 2 loops in a row.
