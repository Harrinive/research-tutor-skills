"""Resolve the teaching-loop data folder (<LOOP>).

Resolution order (mirrors learner-memory's <KB>):
  1. --loop-dir PATH (explicit CLI flag)
  2. $TEACHING_LOOP_DIR, if set.
  3. <skill-dir>/loop-data/, if that directory already exists (private synced
     skill repos; raw .jsonl files are never copied in and are gitignored).
  4. ~/.learner-memory/teaching-loop/ (default for shared installs).
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "templates"


def loop_root(cli_dir: str | None = None) -> Path:
    if cli_dir:
        return Path(cli_dir).expanduser().resolve()
    env = os.environ.get("TEACHING_LOOP_DIR")
    if env:
        return Path(env).expanduser().resolve()
    local_data = SKILL / "loop-data"
    if local_data.is_dir():
        return local_data.resolve()
    return (Path.home() / ".learner-memory" / "teaching-loop").resolve()


def ensure_root(cli_dir: str | None = None) -> Path:
    """Create <LOOP>/teaching/ from templates/, never overwriting existing files."""
    root = loop_root(cli_dir)
    teaching = root / "teaching"
    (teaching / "versions").mkdir(parents=True, exist_ok=True)
    legacy_rules = teaching / "current.md"
    rules_path = teaching / "rules.md"
    if legacy_rules.is_file() and not rules_path.exists():
        legacy_rules.rename(rules_path)
    for src, dst in [
        (TEMPLATES / "rules.md", rules_path),
        (TEMPLATES / "rules.md", teaching / "versions" / "v0.md"),
        (TEMPLATES / "changelog.md", teaching / "changelog.md"),
    ]:
        if src.exists() and not dst.exists():
            shutil.copy2(src, dst)
    return root
