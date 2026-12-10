# Capture: fast, append-only, under the hood

Entry format and evidence strength rules: [../schema.md](../schema.md#raw-logyyyy-mmmd).

## Steps

1. **Append one entry** to `<KB>/log/YYYY-MM.md`. Include `topic:<domain>` (and
   `zotero:<key>` when Zotero is active) in the heading so grep and weekly
   compile route it cleanly. Keep learner questions and explain-backs close to
   their words; tag every `Progress:` line with `(evidence: …, <strength>)`.
2. **Append, nothing more.** Do not edit `ME.md`, `TOPICS.md`, `topics/`,
   `concepts/`, `papers/`, or `CATALOG.md` during capture — except an immediate
   fix when the learner explicitly corrects `<KB>` (step 5).
3. **When.** Append when a concept/stop settles, a confusion resolves, or before
   a session is likely to end — once per finished stop, not every turn.
4. **Quietly.** Do not announce successful capture; mention in one line only if
   it fell back or failed.
5. **Learner statements & corrections.** Direct statements ("I know X well",
   "I haven't read that paper", "don't do Z") are logged as `[stated]`. If they
   explicitly correct `<KB>`, fix the target file right away; if they state a
   new cross-domain teaching rule, note `[stated]` in the log and add it to
   `<LOOP>/teaching/current.md` if `teaching-loop` is active.

## Handoff from `guided-explanation`

Turn each finished stop's handoff (stop question, prediction/check/explain-back
and learner's reply, any detour) into `Covered:`, `Asked:`, `Stuck:`,
`Predicted:`, `Explained back:`, `Skipped:`, and `Progress:` lines graded by
[../schema.md](../schema.md#evidence-of-progress). A detour caused by an
undefined symbol or term counts against the explanation, not the learner.

## Where capture goes, by host

| Host | Capture |
|---|---|
| Local agent with filesystem access (Antigravity, Claude Code, Cursor, Codex) | Append directly to `<KB>/log/YYYY-MM.md` |
| `llm-for-zotero` | Batch session entries into one append at session end; if writes are off, use the Zotero inbox ([zotero.md](zotero.md)) |
| No write access | End the reply with a fenced `Knowledge base log entry` block to paste into `<KB>/log/YYYY-MM.md` |
