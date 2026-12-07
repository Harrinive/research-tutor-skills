# Knowledge base schema

Formats for every file under `<KB>` (the learner's knowledge-base directory;
see [SKILL.md](SKILL.md#knowledge-base-location-kb)). Plain Markdown with YAML
frontmatter, so Obsidian, grep, and any agent can read it. Internal links use
`[[file-stem]]` and resolve against file names anywhere in `<KB>`.

Capture appends to the log, and applies a correction in the same turn only when
the learner asks ([references/capture.md](references/capture.md)). Every other
file is written by the weekly organizing pass
([weekly-organizing.md](weekly-organizing.md)) or by the learner.

## Naming

| Kind | Path | Example stem |
|---|---|---|
| Paper | `papers/<firstauthor><year>-<short-slug>.md` | `shannon1948-communication` |
| Series | `series/<slug>.md` | `information-theory-foundations` |
| Concept | `concepts/<slug>.md` | `channel-capacity` |
| Log | `log/YYYY-MM.md` | `2026-05` |

Stems are lowercase, hyphenated, and unique across `<KB>`. When Zotero is used,
a paper is also matched by its `zotero_key`, so a renamed file keeps working;
update `INDEX.md` and inbound links when renaming.

## Evidence

Every judgment about the learner ends with its evidence:

- `(evidence: log 2026-05-14 shannon)`: the log entry dated `2026-05-14` whose
  heading names that paper or concept.
- `(evidence: zotero 9A2G2N45)`: an optional Zotero item, note, or annotation
  key (or another source note ID).
- `[stated]` (or `[stated YYYY-MM-DD]`) at the start of the line: the learner
  said it themselves.

Several sources: `(evidence: log 2026-05-14 shannon; zotero 9A2G2N45)`.
Where strength matters, add it: `(evidence: log 2026-05-20 shannon, weak)`.

`<!-- pin -->` at the end of a line freezes it: no agent edits or removes it.

## Evidence of progress

Progress is inferred from what the learner does, never from what the tutor
said. Each inference in the log names its evidence and one strength.

| Strength | Signals | Supports |
|---|---|---|
| `strong` | Explains it back in their own words; applies it to a new case; answers a check question correctly; catches an error or a gap; derives a step themselves; writes their own note or annotation on it | `working`, or `fluent` when used unprompted on something new |
| `moderate` | Follow-up that builds on the explanation (presupposes the last step); connects it to something they know; reads the section themselves (own highlights or notes there) | `exposed`, and toward `working` with a second moderate signal on another day |
| `weak` | "I got it", "ok", "thanks", "continue", "next", or moving on without objection | At most `exposed`: the explanation landed well enough to proceed |
| `negative` | Re-asks the same point; a follow-up contradicts the explanation; asks to slow down or go back; a wrong answer to a check question | A Candidate sticking point; no level change on its own |
| none | Paper mentioned, opened, fetched, added to a reference manager, or summarized by an AI; an explanation with no reply | Nothing. Log it as `Mentioned:` at most |

Rules:

- Weak signals do not add up: ten "continue"s are still weak.
- Evidence covers what it was a reply to. "Got it" after a long derivation is
  weak evidence about the derivation as a whole and none about any one step.
- A mention is never a reading. A paper stays `queued` until a log entry shows
  the learner engaged with its content (a question about it, a section they
  worked through, their own note).
- A prediction made before the explanation is graded by its reasoning: a wrong
  guess is not a negative signal; a right guess with a reason is `strong`.
- An explain-back is `strong` evidence for what it gets right; what it gets
  wrong or leaves out is a Candidate sticking point. A skipped prompt is no
  evidence either way.
- When unsure, record less.

Examples:

- Tutor explains Theorem 2; learner: "ok continue". → `Progress: Theorem 2
  explained and received (evidence: learner replied "ok continue", weak)`.
- Learner: "so for a binary symmetric channel with flip probability p, that
  reduces to 1 - H(p)?" → `Progress: applied the capacity formula to BSC
  unprompted (evidence: derived special case in follow-up, strong)`.
- Learner: "can you pull up Smith 2023 too?" and the tutor summarizes it. →
  `Mentioned: [[smith2023-example]] (fetched and summarized by the tutor; no
  sign learner engaged)`.

## Concept levels

| Level | Meaning | Evidence that justifies it |
|---|---|---|
| `none` | A card exists for reference; no evidence the learner engaged with it | — |
| `exposed` | Has seen it explained and received it | A weak or moderate signal, or a note covering it |
| `working` | Can follow an argument that uses it | A strong signal, or moderate signals on two different days |
| `fluent` | Uses or explains it unprompted | Used to reason about something new, or `[stated]` |

Only the weekly pass or the learner changes a level. Moving up needs evidence
of *use*, not of having been told. Moving down needs them to re-ask the basics
in two sessions.

## `learner/profile.md`

Frontmatter: `type: learner-profile`, `updated`. Sections: **Position**,
**Strengths**, **Building up**, **How they learn**. Durable facts only (would
it still be true in three months?). At most 80 lines.

## `learner/teaching-preferences.md`

Frontmatter: `type: teaching-preferences`, `updated`. Sections:
**Explanations**, **Guided pace**, **Producing**, and optionally **PDF / Zotero
annotations**. Only rules specific to this learner; general teaching rules live
in **guided-explanation**. One rule per line, `[stated YYYY-MM-DD]` when the
learner said it, otherwise with evidence. Teaching skills apply these over
their own defaults. At most 60 lines.

## `learner/stuck-points.md`

Frontmatter: `type: stuck-points`, `updated`. Sections:

- **Confirmed**: seen in two or more sessions.
- **Candidates**: seen once.
- **Watch list**: hazards known from the material (for example, a convention
  clash between sources), not yet observed as a difficulty.
- **Resolved**: with the date and the evidence that it stopped recurring.

Entry shape:

```markdown
- **<short name>.** <the pattern, one or two sentences>. What helps: <the
  explanation or framing that worked>. (evidence: …)
```

## `papers/<stem>.md`

```yaml
---
type: paper
title: …
authors: …
year: 2024
venue: …
doi: …                        # optional
arxiv: …                      # optional
zotero_key: ABCD1234          # optional
status: queued | reading | read | discussed | dropped
series: ["[[reading-series]]"] # optional
position: "<one sentence: where the learner is>"
concepts: ["[[concept-a]]", "[[concept-b]]"]
updated: YYYY-MM-DD
---
```

Status meanings, each needing the evidence shown:

| Status | Meaning | Evidence |
|---|---|---|
| `queued` | On the list, mentioned, or summarized by an AI; not engaged with | None needed |
| `reading` | Working through it | A log entry or note showing engagement with a section |
| `read` | Worked through all the parts they intend to | `[stated]`, or entries covering each part |
| `discussed` | Talked through its content without reading closely | A log entry with the learner's own questions or arguments, not just a tutor summary |
| `dropped` | Stopped on purpose | `[stated]` |

Body sections, in order, each optional except the first two:

1. **Claim**: the paper's result in one or two sentences.
2. **Section map**: a table with columns `Section`, `Content`, `Status`. The
   `Status` column says `read`, `skimmed`, `discussed`, `AI summary only`, or
   `not yet`.
3. **Source notes** (e.g., Zotero child notes or external notes): IDs/keys and
   titles in reading order, each marked as learner-written or AI-written.
4. **Not yet read: what it proves**: a short guide to the unread part, clearly
   marked as unread.
5. **Critical points**: assumptions, extrapolations, and gaps raised in
   discussion, labeled with who raised them.
6. **Open questions**: the learner's unanswered questions, in their words, with
   the log entry that raised them. Move one to the log when answered.
7. **Suggested next stops (tutor)**: clearly marked as suggestions.

At most 120 lines. `<KB>` records the learner's state, not the paper: point to
sections and notes instead of copying content.

## `series/<slug>.md`

An ordered reading list (optionally mirroring a Zotero collection).

```yaml
---
type: series
zotero_collection: ABCD1234   # optional
goal: "<one sentence: why the learner is reading these>"
updated: YYYY-MM-DD
---
```

Body: a table with columns `#`, `Paper` (`[[stem]]`), `Key / ID` (optional),
`Status`, `Bridge` (what carries over from the previous paper: notation,
results, conventions). Then **Next**: the paper and section to pick up. At most
60 lines.

## `concepts/<slug>.md`

```yaml
---
type: concept
level: none | exposed | working | fluent
papers: ["[[shannon1948-communication]]"]
related: ["[[entropy]]"]
updated: YYYY-MM-DD
---
```

Sections: **Learner's state** (level with evidence, what they can do with it so
far), **Key facts** (the few statements worth keeping at hand, with notation),
**Conventions** (a table by source, only when sources differ), **Open**. At
most 60 lines.

## `log/YYYY-MM.md`

Append-only; newest at the bottom; never rewrite past entries (a correction is
a new entry). A new month starts a new file with the header line
`# Log: YYYY-MM`. Entry shape, at most about 10 lines:

```markdown
## YYYY-MM-DD · <host> · [[paper-or-concept]] · zotero:<key> · series:[[slug]]
- Covered: <sections, concepts>
- Asked: <their questions, close to their words>
- Stuck: <where an explanation did not land, and what finally worked>
- Predicted: <their guess before a reveal, and how it compared>
- Explained back: <their own summary, close to their words, and the feedback>
- Skipped: <a prompt they skipped>
- Progress: <what you infer they can now do> (evidence: <what they said or did>, <strength>)
- Mentioned: <papers or topics named but not engaged with>
- Series: <a new reading list, in order, with optional keys/IDs>
- Zotero: <highlight or note IDs the tutor wrote>
- Open: <what stays unanswered>
```

Drop any line or heading part that has nothing to say (`zotero:` when Zotero is
not used or for a concept session; `series:` for a standalone paper).
`[[paper-or-concept]]` may name a paper that has no file yet; the weekly pass
creates it if the entry shows engagement. `<host>` is a short slug such as
`claude-code`, `cursor`, `antigravity`, `codex`, `claude-app`, or
`llm-for-zotero`. A backfilled entry says so in its heading and names its
source. A correction from the learner is an entry with heading
`<host> · correction` whose lines start with `[stated]`. The weekly pass writes
its own entry: `## YYYY-MM-DD · weekly organizing`.

## `INDEX.md`

One line per file: `- path — description`, grouped by Learner, Series, Papers,
Concepts, Log. The header line `Last organized: YYYY-MM-DD` (or
`Last organized: never`) is updated only by the weekly pass.
