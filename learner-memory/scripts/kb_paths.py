"""Shared <KB> path resolution for learner-memory scripts.

Resolution order:
  1. --kb PATH (explicit CLI flag)
  2. $LEARNER_MEMORY_KB (fallback: $RESEARCH_TUTOR_KB)
  3. <skill-dir>/knowledge-base/ if it already exists (private synced skill repos)
  4. ~/.learner-memory/knowledge-base/ (default for shared installs)
"""
from __future__ import annotations

import os
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def resolve_kb(cli_kb: str | None = None, *, prefer_local_create: bool = False) -> Path:
    if cli_kb:
        return Path(cli_kb).expanduser().resolve()
    env_kb = os.environ.get("LEARNER_MEMORY_KB") or os.environ.get("RESEARCH_TUTOR_KB")
    if env_kb:
        return Path(env_kb).expanduser().resolve()
    local_kb = SKILL_DIR / "knowledge-base"
    if prefer_local_create or local_kb.is_dir():
        return local_kb.resolve()
    return (Path.home() / ".learner-memory" / "knowledge-base").resolve()


def parse_frontmatter(text: str) -> dict[str, str]:
    """Parse flat key: value YAML frontmatter without external dependencies."""
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}
    data: dict[str, str] = {}
    for line in text[4:end].splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        val = val.strip()
        if "  #" in val:
            val = val.split("  #", 1)[0].strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        data[key.strip()] = val
    return data
