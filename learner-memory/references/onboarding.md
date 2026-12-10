# Onboarding: first-run setup

Read when `<KB>/ME.md` does not exist yet (or the learner asks to initialize).

## Steps

1. **Initialize `<KB>` mechanically:**
   ```bash
   python3 "<skill-dir>/scripts/init_kb.py"
   ```
   Pass `--kb <path>` (or set `LEARNER_MEMORY_KB`) for a custom location
   (Obsidian vault or private repo), or `--local` to create
   `<skill-dir>/knowledge-base/`. Without flags it creates
   `~/.learner-memory/knowledge-base/` and never overwrites existing files.

2. **Run a short intake (4 questions in one turn)** — skip anything already
   known:
   1. **Role & core strengths:** What is your background, and which areas can
      agents assume fluent?
   2. **Current goals & domains:** Which 1–3 big topics are you actively
      learning or researching right now, and which adjacent areas are unfamiliar
      (useful for paper digests)?
   3. **Teaching preferences (for `teaching-loop`):** Any upfront `[stated]`
      rules for how you want explanations paced or structured (recorded in
      `<LOOP>/teaching/current.md` if `teaching-loop` is initialized)?
   4. **Tools & language:** Do you read in Zotero (`llm-for-zotero`) and want
      PDF highlight/underline anchors? Preferred `<KB>` language (default
      English)?

   If the learner says `"skip setup"` or `"just teach me"`, initialize defaults
   and start teaching immediately; `<KB>` will populate from the log.

3. **Write starter files:** Populate `<KB>/ME.md` with `[stated YYYY-MM-DD]`
   entries, create starter L1 `topics/<domain>.md` files only for domains with
   real structure (1–3 max), and list them in `<KB>/TOPICS.md`.

4. **Verify:** Run `build_catalog.py` and `check_kb.py` (with `--kb <KB>` if
   custom) and confirm 0 errors.

5. **Mention weekly compile once** in one line ("Ask 'compile my memory' anytime
   or schedule [../weekly-compile.md](../weekly-compile.md) weekly"), then move
   straight to the learner's question.
