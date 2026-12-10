"""Where the teaching loop keeps its data (<LOOP>).

Resolution order (mirrors research-tutor's <KB>):
  1. $TEACHING_LOOP_DIR, if set.
  2. <skill-dir>/loop-data/, if that directory already exists (supports private
     dotfiles/skills monorepos; gitignored and stripped when publishing).
  3. ~/.research-tutor/teaching-loop  (default for shared installs: next to
     research-tutor's default knowledge base, but not inside it, because
     transcripts and analyses are not knowledge-base files).
"""
import os
import shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "templates"


def loop_root() -> Path:
    env = os.environ.get("TEACHING_LOOP_DIR")
    if env:
        return Path(env).expanduser().resolve()
    local_data = SKILL / "loop-data"
    if local_data.is_dir():
        return local_data.resolve()
    return Path.home() / ".research-tutor" / "teaching-loop"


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
