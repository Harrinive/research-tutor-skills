# Knowledge-base schema

Formats, file-creation triggers, and evidence rules for `<KB>`
([SKILL.md](SKILL.md#knowledge-base-location-kb)). Plain Markdown with YAML
frontmatter so Obsidian, grep, scripts, and any agent can read it. Internal
links use `[[file-stem]]` and resolve against stems anywhere in `<KB>`.

## File-creation triggers (prevent sprawl)

Open a new file only when it clears its trigger:

| Layer | Path | Open a new file when… | Line cap |
|---|---|---|---|
| **L0** | `ME.md` | Initialized once at onboarding | 60 |
| **L0** | `TOPICS.md` | Initialized once at onboarding | 50 |
| **L1** | `topics/<domain>.md` | Distinct field that is either a **core profile pillar** (multiple subtopics) OR has **≥ 2 papers/concepts** (or an active reading track). Split an existing topic only when it passes ~100 lines. Outside-core unfamiliar areas stay as one line in `ME.md`. | 100 |
| **L2** | `concepts/<slug>.md` | Concept received **real teaching or repeated use** (not a passing buzzword). | 60 |
| **L2** | `papers/<stem>.md` | Learner **engaged with its content** (question, worked section, or own note). Never create a paper file from `Mentioned:` alone. | 120 |
| **Raw** | `log/YYYY-MM.md` | First event of a new calendar month. | — |
| **Index** | `CATALOG.md` | Generated automatically by `scripts/build_catalog.py`; never hand-edited. | — |

## Naming

Stems are lowercase, hyphenated, and unique across `<KB>`:
- Topic: `topics/<domain-slug>.md` (e.g., `qec`, `sc-qubits-and-cqed`)
- Concept: `concepts/<slug>.md` (e.g., `syndrome-circuits`)
- Paper: `papers/<firstauthor><year>-<short-slug>.md` (e.g., `shannon1948-communication`)
- Log: `log/YYYY-MM.md`

When Zotero is used, papers also carry `zotero_key` so `CATALOG.md` grep finds
them even after a rename.

## Evidence

Every judgment about the learner ends with its source:
- `(evidence: log 2026-05-14 shannon)` — dated log entry whose heading names it.
- `(evidence: zotero 9A2G2N45)` — optional Zotero item/note/annotation key.
- `[stated]` or `[stated YYYY-MM-DD]` at the start of the line — stated directly
  by the learner.
- `<!-- pin -->` at line end freezes the line against agent edits.

## Evidence of progress

Progress is inferred from what the **learner** produces, never from what the
tutor explained. Every `Progress:` line names its evidence and strength:

| Strength | Signals | Supports |
|---|---|---|
| `strong` | Explains back in own words; applies to a new case; answers a prediction/check with reasoning; catches an error or gap; derives a step; writes own note/annotation | `working`, or `fluent` when used unprompted on something new |
| `moderate` | Follow-up building on the explanation; connects to prior knowledge; reads section themselves (own highlights/notes) | `exposed`, and toward `working` with a second moderate signal on another day |
| `weak` | `"got it"`, `"ok"`, `"thanks"`, `"continue"`, moving on without objection | At most `exposed` |
| `negative` | Re-asks the same point; follow-up contradicts explanation; wrong check answer; asks to slow down/restart | Candidate pitfall on the topic/concept node (or `What loses me` in `teaching-loop` if cross-domain); no level change alone |
| none | Paper mentioned, fetched, imported, or AI-summarized; explanation with no reply | Nothing (`Mentioned:` only) |

Rules:
- Weak signals never add up (ten `"continue"`s stay weak).
- Evidence covers only what it replied to.
- A pre-reveal prediction is graded on reasoning: a wrong guess is not negative;
  a right guess with reasoning is `strong`.
- An explain-back is `strong` for what it gets right; gaps or errors become
  pitfalls or open questions on the relevant node. A skipped prompt is no
  evidence either way.
- When unsure, record less.

## Concept levels

| Level | Meaning | Evidence required |
|---|---|---|
| `none` | Tracked gap; no active engagement yet | — |
| `exposed` | Seen explained and received | Weak or moderate signal |
| `working` | Can follow and apply arguments using it | One `strong` signal, or `moderate` on two different days |
| `fluent` | Uses or explains unprompted in new contexts | Unprompted transfer, or `[stated]` |

Only `weekly-compile.md` or the learner raises a level. Lowering a level needs
two sessions re-asking the basics (and never overwrites a learner-set level; add
a dated note beneath instead).

---

## File formats

### L0: `ME.md`

```yaml
---
type: learner-me
updated: YYYY-MM-DD
---
```

Sections (≤ 60 lines total): **Position & goals** (durable role, thesis/horizon),
**Core strengths** (short summary of fluent pillars for analogies),
**Unfamiliar outside core** (1–2 lines for fields without an L1 topic yet — key
for lightweight digests), **Reading & digest lens** (how they scan papers and
what makes a summary useful), **Workflow & tools** (KB language, passive
posture, Zotero scheme pointer, and pointer to `<LOOP>/teaching/current.md`).

### L0: `TOPICS.md`

```yaml
---
type: topics-index
last_organized: YYYY-MM-DD   # or "never"
---
```

One compact block or bullet per file in `topics/`:
`- [[<domain>]] (\`topics/<domain>.md\`) — <overall level> · <active/stale YYYY-MM> · <one-line scope & current focus/next stop>`
Keep ≤ 50 lines. Always kept in 1-to-1 sync with `topics/*.md`.

### L1: `topics/<domain>.md`

```yaml
---
type: topic
domain: <domain-slug>
level: none | exposed | working | fluent | mixed
updated: YYYY-MM-DD
---
```

Sections (≤ 100 lines total):
1. **Subtopics** — grouped `###` or compact bullets with level (`fluent` /
   `working` / `exposed` / `gap`) and `[[concept]]` / `[[paper]]` links.
2. **Reading & research tracks** *(optional)* — ordered sequences (what used to
   be `series/` or project threads) as a compact table (`#`, `Paper / Thread`,
   `Key/ID`, `Status`, `Bridge`) plus **Next**. Once a track closes, collapse it
   to 1–2 lines under its subtopic.
3. **Domain pitfalls & conventions** *(optional)* — recurring misconceptions,
   background traps, or cross-paper convention clashes specific to this domain
   (what helps + evidence). Cross-domain communication traps go in
   `teaching-loop/teaching/current.md`, not here.

### L2: `concepts/<slug>.md`

```yaml
---
type: concept
domain: <domain-slug>         # matches a file stem in topics/
level: none | exposed | working | fluent
papers: ["[[shannon1948-communication]]"]
related: ["[[other-concept]]"]
last_practiced: YYYY-MM-DD
updated: YYYY-MM-DD
---
```

Sections (≤ 60 lines total): **Learner's state** (level with evidence),
**Key facts** (the few statements worth keeping at hand, with notation),
**Conventions** *(optional table when sources disagree)*, **Pitfalls**
*(optional concept-specific misconceptions & what helped)*, **Open**.

### L2: `papers/<stem>.md`

```yaml
---
type: paper
domain: <domain-slug>         # primary topic stem in topics/
title: …
authors: …
year: 2024
venue: …
doi: …                        # optional
arxiv: …                      # optional
zotero_key: ABCD1234          # optional
status: queued | reading | read | discussed | dropped
position: "<one sentence: where the learner is>"
concepts: ["[[concept-a]]"]
updated: YYYY-MM-DD
---
```

Status meanings:
- `queued`: on a track, not engaged with yet.
- `reading`: log/note shows active engagement with a section.
- `read`: `[stated]` finished, or entries covering intended parts.
- `discussed`: talked through with learner's own questions/arguments (never from
  an AI summary alone).
- `dropped`: `[stated]` stopped on purpose.

Body sections (≤ 120 lines total; only first two required):
1. **Claim** (1–2 sentences)
2. **Section map** (`Section | Content | Status`, where status is `read`,
   `skimmed`, `discussed`, `AI summary only`, or `not yet`)
3. **Source notes** (Zotero child notes/highlights, marked learner- vs AI-written)
4. **Critical points** (assumptions, extrapolations, gaps raised in discussion)
5. **Open questions** (in learner's words + log date)
6. **Suggested next stops (tutor)**

Record the **learner's state**, not a textbook summary of the paper.

### Raw: `log/YYYY-MM.md`

Append-only; newest at bottom; never rewrite past entries. New month starts
with `# Log: YYYY-MM`. Entry shape (~5–10 lines):

```markdown
## YYYY-MM-DD · <host> · [[paper-or-concept]] · topic:<domain> · zotero:<key>
- Covered: <sections, concepts>
- Asked: <questions, close to learner's words>
- Stuck: <where an explanation failed and what worked>
- Predicted: <pre-reveal guess and how it compared>
- Explained back: <learner's own summary and feedback>
- Skipped: <prompt skipped>
- Progress: <inferred capability> (evidence: <what they did>, <strength>)
- Mentioned: <papers/topics named without engagement>
- Track: <new reading sequence or next-stop change>
- Zotero: <highlight or note IDs written>
- Open: <still unanswered>
```

Drop empty fields and unused heading tags. Corrections use heading
`## YYYY-MM-DD · <host> · correction · <target>` with `[stated]` lines. Weekly
compile appends `## YYYY-MM-DD · weekly compile`.
