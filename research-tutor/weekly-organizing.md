# Weekly organizing

Turns the week's raw log into an organized knowledge base: paper status and
position, series progress, concept levels, sticking points, profile, and
`INDEX.md`. Capture appends, and applies a correction at once only when the
learner asks ([references/capture.md](references/capture.md)). This pass does
all other organizing.

**Schedule:** weekly (via a scheduled automation or cron job if configured), or
whenever the learner asks ("organize the knowledge base", "update my profile").
A run that finds no new log entries and no Zotero inbox notes only updates
`Last organized` and reports "nothing new".

## Steps

1. **Collect.** Resolve `<KB>` ([SKILL.md](SKILL.md#knowledge-base-location-kb))
   and read `Last organized` in `<KB>/INDEX.md`. Gather every log entry after
   that date across month files (or all entries if `Last organized: never`).
2. **Import the Zotero inbox (optional).** If a Zotero tool is available, find
   notes tagged `knowledge-base-inbox` (and the legacy tag `kb-inbox`). Append
   each to the log file for its date, with a heading ending
   `(imported from zotero <note key>)`, then replace the tag with
   `knowledge-base-imported`. Do not delete the note. If Zotero is used by this
   learner but no Zotero tool is available in this session, say that the inbox
   was not checked.
3. **Apply learner corrections first.** Entries with `[stated]` lines override
   earlier inferences. Make sure each correction is reflected in the files.
4. **Judge, entry by entry,** using the evidence rules in
   [knowledge-base-schema.md](knowledge-base-schema.md#evidence-of-progress).
   - **Papers:** create a missing paper file only when an entry shows the
     learner engaged with its content; a paper that was only `Mentioned:` gets
     at most a `queued` file. Reconcile `status`, `position`, the section map,
     and Open questions with the latest entries. Never set `read` or
     `discussed` from a tutor summary alone.
   - **Series:** create a `series/` file for a new reading list; update each
     paper's status, the Bridge column, and **Next**.
   - **Concept levels:** raise a level only on evidence of use, as the level
     table requires. Weak signals ("got it", "continue") support at most
     `exposed`. Add the evidence, with its strength, to the card's state
     section. Create a card for a concept that got real teaching; record new
     conventions from the log in its Conventions table.
   - **Sticking points:** a pattern in two or more entries becomes Confirmed. A
     single occurrence goes to Candidates. A Confirmed point with no recurrence
     in the next two sessions on related material moves to Resolved, with the
     date.
   - **Watch list:** promote an item to Candidates when a log entry shows it
     actually tripped the learner.
   - **Teaching preferences:** add each new `[stated]` teaching rule from the
     log to `learner/teaching-preferences.md` when it is specific to this
     learner. If a rule is general pedagogy that would help any learner, flag
     it in the report as a candidate improvement for **guided-explanation**
     rather than duplicating general rules in `teaching-preferences.md`. A
     tutor habit that drew a negative signal twice (for example, an undefined
     term) may be added as a rule with its evidence.
   - **Profile:** change only for a durable shift — for example, a topic moving
     from Building up to Strengths, or a `[stated]` correction.
5. **Respect learner lines.** Do not delete a `[stated]` line or a line ending
   in `<!-- pin -->`. Do not lower a level the learner set. If the evidence
   disagrees, add a line beneath: `Note YYYY-MM-DD: <what the log shows>
   (evidence: …)`.
6. **Tidy.** Run `python3 scripts/check_knowledge_base.py` (passing `--kb <KB>`
   if needed) and fix every `ERROR` it prints (`WARN` lines are judgment
   calls). It checks frontmatter, size limits, links, log headings, and
   `INDEX.md`; do not re-check those by hand. Then merge duplicate concept
   cards and update their links.
7. **Record.** Append a `## YYYY-MM-DD · weekly organizing` entry to the
   current log file listing each change on one line, with the file. Set
   `Last organized` in `INDEX.md`.
8. **Report** to the learner in a few lines: what they worked on this week,
   what changed in `<KB>`, and the next stop in each active paper or series.
   Commit only if `<KB>` lives in a git repo and the run was configured to
   commit; then use the message `research-tutor: weekly organizing YYYY-MM-DD`.

## Anti-patterns

| Anti-pattern | Shape instead |
|---|---|
| Marking a paper read because the tutor summarized it | `queued` until the learner engaged with it |
| Raising a level because a topic was explained, or on "got it" | Raise on evidence of use |
| Rewriting past log entries to tidy them | The log is append-only; fix in a new entry |
| Turning one confusion into a Confirmed sticking point | One occurrence is a Candidate |
| Silently overriding a learner's `[stated]` or pinned line | Add a dated note beneath it |
| Summarizing papers into `<KB>` during tidying | Keep the learner's state; point to sources |
