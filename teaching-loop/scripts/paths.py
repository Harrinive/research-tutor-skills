"""Where the teaching loop keeps its data.

Learner data never lives inside the skill folder, so `git pull` never conflicts with it.
Resolution order:
  1. $TEACHING_LOOP_DIR
  2. ~/.research-tutor/teaching-loop  (next to research-tutor's default knowledge base, but not inside it:
     transcripts and analyses are not knowledge-base files)
"""
import os
import shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "templates"


def loop_root() -> Path:
    env = os.environ.get("TEACHING_LOOP_DIR")
    root = Path(env).expanduser().resolve() if env else Path.home() / ".research-tutor" / "teaching-loop"
    return root


def ensure_root() -> Path:
    """Create the data folder and the teaching/ files from templates/, never overwriting."""
    root = loop_root()
    teaching = root / "teaching"
    (teaching / "versions").mkdir(parents=True, exist_ok=True)
    for src, dst in [(TEMPLATES / "current.md", teaching / "current.md"),
                     (TEMPLATES / "current.md", teaching / "versions" / "v0.md"),
                     (TEMPLATES / "changelog.md", teaching / "changelog.md")]:
        if not dst.exists():
            shutil.copy2(src, dst)
    return root
