# Zotero: inbox, PDF anchoring, and rendering (optional)

Read only when the host is `llm-for-zotero` or Zotero tools are active.

## Finding the paper

Grep `<KB>/CATALOG.md` (or `<KB>/papers/`) for the paper's `zotero_key`. Put
`zotero:<key>` in every log heading for that paper.

## Capture fallback: the inbox

When file writes are off or declined, create a child note on the paper titled
`Knowledge base log YYYY-MM-DD`, tagged `knowledge-base-inbox`. Weekly compile
imports it into `log/YYYY-MM.md` and retags it `knowledge-base-imported` (also
handles legacy `kb-inbox`).

## PDF anchoring (single source of truth)

When teaching from a PDF open in Zotero, leave clean signposts so the paper
remains reviewable without chat history (override defaults via `ME.md` `## Workflow & tools`):

- **Few anchors:** 1–2 short verbatim anchors per stop (~12–18 per paper); one
  anchor per idea. Merge overlapping anchors before session end.
- **Two tiers (default scheme):**
  - *Key* (~1/3, story-carrying claims): **yellow highlight** (`#ffd400`) on a
    keyword, short phrase, or short sentence (≤ ~15 words).
  - *Supporting* (definitions, numbers, caveats): **blue underline** (`#2ea8e5`)
    on the longer carrying sentence.
- **Tags & comments (default):** untagged and **no comments** on tutor
  annotations (explanations stay in chat; learner adds own comments when
  wanted). If comments are enabled by the learner, they must stand alone (no
  stop numbers, no chat references).
- **Headline caveats:** when the abstract/intro quotes a number qualified in the
  body (restricted scope, extrapolation, weaker definition), anchor the
  qualifying sentence too.
- **Clickable quotes in chat:** place verbatim `>` blockquotes at the point of
  the argument that uses them, with the source label (e.g., `(Author et al.,
  2024)`) alone on the next line in `llm-for-zotero`. Use `[[quote:ID]]` only
  when supplied verbatim by `paper_read`; never invent IDs or page numbers.
- If annotation fails, say so in one line and place the quotes in the reply. Log
  written IDs under `Zotero:` in the capture entry.

## Evidence & rendering

- Learner-written highlights/notes are `moderate`–`strong` evidence
  ([../schema.md](../schema.md#evidence-of-progress)); tutor-written annotations
  are **not** evidence of learner progress.
- In `llm-for-zotero`, never put unescaped pipes (`|`, e.g., bra-ket `|ψ⟩`)
  inside Markdown table cells — they break the table parser.
