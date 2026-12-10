# Weekly compile

Compiles raw log entries upward through the three-tier memory tree:
`log/YYYY-MM.md` → **L2** (`papers/`, `concepts/`) → **L1** (`topics/`) →
**L0** (`TOPICS.md`, `ME.md`) → auto-generated `CATALOG.md`.

**Schedule:** weekly (scheduled automation) or on request ("compile my memory",
"organize my knowledge base"), and triggered at `/teaching-loop break`. If no
new log entries or Zotero inbox notes exist since `last_organized`, update
`last_organized` in `TOPICS.md` and report `"nothing new"`.

## Steps

1. **Collect.** Resolve `<KB>` (`scripts/kb_paths.py`) and read
   `last_organized` in `<KB>/TOPICS.md`. Gather every entry after that date
   across `<KB>/log/*.md` (or all entries if `never`).
2. **Import Zotero inbox (optional).** If Zotero tools are available, find notes
   tagged `knowledge-base-inbox` (or legacy `kb-inbox`), append each to its
   month's log with heading ending `(imported from zotero <key>)`, and retag as
   `knowledge-base-imported`. Do not delete notes. If Zotero is used but tools
   are absent here, note that the inbox was not checked.
3. **Apply learner corrections first.** `[stated]` correction entries override
   earlier inferences. If a newer `[stated]` line explicitly supersedes an older
   one, update the active file (the old line remains preserved in `log/`).
4. **Update L2 leaves (`papers/`, `concepts/`)** using the file-creation
   triggers and evidence table in [schema.md](schema.md):
   - **Papers:** create a new `papers/<stem>.md` *only* when an entry shows
     learner engagement (never for `Mentioned:` alone). Update `status`,
     `position`, section map, source notes, open questions, and `updated`.
   - **Concepts:** create a card when a concept got real teaching or repeated
     use. Raise `level` only on qualifying evidence of use; update
     `last_practiced` and `updated`. Record source disagreements in
     `## Conventions` and concept-specific misconceptions in `## Pitfalls`.
     Merge duplicate concept cards and update inbound `[[links]]`.
5. **Roll up into L1 (`topics/<domain>.md`):**
   - For every touched L2 card or logged non-paper research thread, update its
     parent `topics/<domain>.md`: subtopic levels, active **Reading & research
     tracks** (collapse finished tracks to 1–2 lines), **Domain pitfalls**, and
     links to new L2 leaves.
   - Open a new `topics/<domain>.md` only if a domain meets the L1 trigger in
     [schema.md](schema.md#file-creation-triggers-prevent-sprawl). Split an L1
     topic if it exceeds 100 lines.
6. **Route cross-domain teaching patterns:**
   - Do **not** add cross-domain communication rules or tutor habits to `<KB>`.
   - If a new `[stated]` teaching rule or recurring cross-domain failure mode
     appeared in the log, flag it for `teaching-loop` (`<LOOP>/teaching/current.md`,
     applied at the next break or immediately if `[stated]`).
   - Update `ME.md` only for durable shifts (role, thesis focus, core pillar,
     outside-core gap, or tool setting).
7. **Refresh L0 `TOPICS.md` & rebuild `CATALOG.md`:**
   - Sync `TOPICS.md` entries (overall level, freshness `YYYY-MM`, current focus
     / next stop) with `topics/*.md`, and set `last_organized: YYYY-MM-DD`.
   - Run:
     ```bash
     python3 "<skill-dir>/scripts/build_catalog.py"
     python3 "<skill-dir>/scripts/check_kb.py"
     ```
   - Fix every `ERROR` printed by `check_kb.py` (`WARN` lines are judgment calls).
8. **Record & report:**
   - Append `## YYYY-MM-DD · weekly compile` to the current month's log listing
     each change on one line.
   - Report in a few lines: what was worked on, what changed across L2/L1/L0,
     any >90-day stale items surfaced by `CATALOG.md`, and the next stop in each
     active track. Commit only if configured (`learner-memory: weekly compile YYYY-MM-DD`).

## Anti-patterns

| Anti-pattern | Shape instead |
|---|---|
| Creating L2 paper files for `Mentioned:` papers | Leave them in `log/` or as track rows until engaged |
| Raising a level because the tutor explained it or on `"got it"` | Raise only on evidence of active use |
| Rewriting past log entries to clean them up | Log is append-only; fix in a new entry |
| Leaving pitfalls or reading tracks out of sync with L1 `topics/` | Roll every touched L2 change up into L1 and L0 |
| Silently overwriting `[stated]` or `<!-- pin -->` lines | Add a dated note beneath unless explicitly superseded by the learner |
