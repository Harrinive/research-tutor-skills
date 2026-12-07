# Onboarding: first-run setup

Read this when `<KB>/INDEX.md` does not exist yet (or when the learner asks to
initialize or reset their knowledge base).

## Steps

1. **Initialize `<KB>` mechanically.** Run:

   ```bash
   python3 scripts/init_knowledge_base.py
   ```

   Pass `--kb <path>` (or set `RESEARCH_TUTOR_KB`) if the learner wants `<KB>`
   in a custom folder (for example, inside an Obsidian vault or a private notes
   repo). Without flags, it creates `~/.research-tutor/knowledge-base/` from
   `templates/` and never overwrites existing files. If shell tools are
   unavailable, copy the files from `templates/` into `<KB>` and create empty
   `papers/`, `series/`, `concepts/`, and `log/` directories.

2. **Run a short intake (4–5 questions in one turn).** Use the host's
   multiple-choice tool where helpful, or one concise numbered list. Skip
   anything the learner already told you:
   1. **Role & field:** What is your background, and which areas are already
      solid strengths?
   2. **Building up:** Which topics, methods, or reading goals are you
      currently trying to learn?
   3. **Teaching style:** Do you prefer step-by-step walk-throughs or
      all-at-once explanations? Intuition/story first or derivations first?
   4. **Active recall:** Would you like the default three prompts (prerequisite
      map before a new paper, quick prediction before key results, short
      explain-back after finishing), or would you prefer to adjust or disable
      any of them?
   5. **Tools & language (optional):** Do you read papers in Zotero /
      `llm-for-zotero` (and want PDF highlight/underline anchors), and what
      language should `<KB>` use (default English)?

   If the learner says "skip setup" or "just teach me", initialize `<KB>` with
   the defaults, note that setup was skipped, and start teaching right away —
   their profile will fill in gradually from the log.

3. **Write the starter files.** Record the learner's answers in
   `<KB>/learner/profile.md` and `<KB>/learner/teaching-preferences.md` using
   `[stated YYYY-MM-DD]` tags. Update the descriptions in `<KB>/INDEX.md` if
   helpful.

4. **Verify.** Run `python3 scripts/check_knowledge_base.py` (with `--kb <KB>` if
   using a custom path) and confirm zero errors.

5. **Mention weekly organizing once.** In one line at the end of setup, let the
   learner know they can run "organize my knowledge base" anytime (or schedule
   a weekly run of [../weekly-organizing.md](../weekly-organizing.md)), then
   move straight into whatever they came to read or learn.
