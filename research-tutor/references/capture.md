# Capture: fast, append-only, under the hood

Read when it is time to record progress. Entry format:
[../knowledge-base-schema.md](../knowledge-base-schema.md#logyyyy-mmmd).

## Steps

1. **Append one entry** to `<KB>/log/YYYY-MM.md` in the schema's entry shape.
   Include `zotero:<key>` in the heading when Zotero is active. Keep the
   learner's questions and any explain-back close to their words, and name the
   evidence and strength on `Progress:`.
2. **Append, nothing more.** Do not read the log back, do not edit paper files,
   concept cards, series files, `INDEX.md`, profile, preferences, or stuck
   points, and do not create files other than a new month's log — except a
   correction the learner explicitly asks for (step 5). A missing paper file is
   fine: the weekly pass creates it.
3. **When.** Append whenever a key concept has been explained, or a confusion
   sorted out, and the topic settles; and before a session is likely to end. In
   a guided walk-through this usually means once per finished stop, not per
   turn. Several entries in one session are fine; one entry per turn is not.
4. **Quietly.** Do not announce a capture that succeeded. Mention it in one
   short line only when it fell back (a Zotero note, a paste block) or failed.
5. **Learner's own statements.** "I know X well", "mark Y as understood", or a
   new teaching rule ("don't do Z") go in the log as `[stated]`. When the
   learner corrects `<KB>` ("I haven't read that paper"), log the correction as
   `[stated]` and, because they asked, also fix the file at once.

## Handoff from guided-explanation

**guided-explanation** reports at the end of each stop: the stop's question,
the check question and the learner's answer (or reply), and any detour. Turn
that into `Covered:`, `Asked:`, `Stuck:`, and `Progress: … (evidence: …,
strength)` lines, plus `Predicted:`, `Explained back:`, or `Skipped:` when
those happened, grading strength by the schema's evidence table. A detour for a
missing definition counts against the explanation, and mildly against the stop.

## Where capture goes, by host

| Host | Capture |
|---|---|
| Local agent with filesystem access (Claude Code, Cursor, Antigravity, Codex, Claude app with folder connected) | Append directly to `<KB>/log/YYYY-MM.md` (see [../SKILL.md](../SKILL.md#knowledge-base-location-kb)) |
| `llm-for-zotero` agent | File writes may require confirmation, so batch the session's entries into one append at the end. If file tools are off or declined, use the Zotero inbox ([zotero.md](zotero.md)) |
| No write access | End the reply with a fenced block titled `Knowledge base log entry` that the learner can paste into `<KB>/log/YYYY-MM.md` |

## Reading a series of papers

A series is an ordered reading list (optionally mirroring a Zotero collection).

- Name the series in the log heading (`series:[[slug]]`) whenever the paper
  belongs to one. If the learner starts a new series ("I want to read these
  five papers in order"), log the list (with optional keys/IDs) under
  `Series:`; the weekly pass creates the `series/` file.
- When they finish a paper or move to the next one, say so in the log
  (`Progress: moved on to <next> in [[slug]]`).
- Between papers, carry over what the learner already knows from earlier papers
  in the series rather than re-explaining shared background.
