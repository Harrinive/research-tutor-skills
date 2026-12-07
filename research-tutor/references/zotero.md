# Zotero: notes, inbox, and PDF anchoring (optional)

Everything **research-tutor** does inside Zotero. Read only when the host is
`llm-for-zotero` or a session has Zotero tools. Learners who do not use Zotero
can ignore this file.

## Finding the paper

Match the active paper's Zotero item key against `zotero_key` in
`<KB>/papers/` (grep). Put `zotero:<key>` in every log heading for that paper.
A Zotero collection may also match `zotero_collection` in a `<KB>/series/`
file.

## Capture fallback: the inbox

When file writes are off or declined, create a child note on the paper titled
`Knowledge base log YYYY-MM-DD`, holding the log entries, tagged
`knowledge-base-inbox`. The weekly pass imports it and retags it
`knowledge-base-imported` (and also imports the legacy tag `kb-inbox`).

## Anchoring a lesson in the PDF

When teaching from a PDF open in Zotero (with **guided-explanation** or not),
leave the lesson's key quotes in the PDF so it survives without the chat.
Always read `<KB>/learner/teaching-preferences.md` first — learner rules there
override the defaults below.

- **Few anchors.** About 1–2 per stop or topic, and roughly 12–18 for a whole
  paper. One anchor per idea: if two sentences carry the same point, annotate
  the better one.
- **Two tiers (default scheme, overridable in `teaching-preferences.md`).**
  - *Key* (claims that carry the story, about a third): **yellow highlight**
    `#ffd400` on a keyword, short phrase, or short sentence (~15 words or
    fewer). Highlight the phrase, not the paragraph.
  - *Supporting* (definitions, numbers, caveats): **blue underline** `#2ea8e5`
    on the longer sentence that carries it.
- **Tags and comments (defaults).** Unless `teaching-preferences.md` asks
  otherwise, leave tutor annotations untagged and without comments (explanations
  go in the reply; the learner adds their own comments where needed). When
  comments are enabled, every comment must stand alone — no stop numbers, no
  references to the chat.
- **Headline caveats.** When the abstract or introduction states a number that
  the body qualifies (for example, a restricted scope, an extrapolated figure,
  or a weaker definition), mark the qualifying sentence in the body too and
  point to it in the reply.
- **Consolidate before the session ends.** List the session's annotations,
  merge overlaps, check the key/supporting split, and confirm the abstract's
  key claims are anchored.
- **Answers to the learner's questions** that add a lasting point get their own
  anchor on the nearest supporting sentence.
- **Clickable quotes where they are used.** In the reply, put each quote at the
  point of the argument that relies on it. In `llm-for-zotero`, write a `>`
  blockquote of the exact source text (extraction artifacts included) with the
  tool's source label (e.g., `(Author et al., 2024)`) alone on the next line so
  the plugin makes it clickable. Use a `[[quote:ID]]` anchor only when a
  `paper_read` result supplies an ID for that exact sentence. Never invent IDs
  or page labels.
- If annotation fails, say so in one line and put the quotes in the reply.
- Log the highlight or note IDs in the capture entry (`Zotero: highlights …`).

## Evidence from Zotero

The learner's own highlights, annotations, or notes in a section are moderate
to strong evidence
([../knowledge-base-schema.md](../knowledge-base-schema.md#evidence-of-progress)).
Tutor-written notes and highlights are not evidence of anything the learner
did.

## Rendering in `llm-for-zotero`

- Do not put unescaped pipes — such as bra-ket notation (`|ψ⟩`) — inside
  Markdown table cells: the `|` breaks the table parser and the reply may fail
  to render. Avoid pipes in tables.
