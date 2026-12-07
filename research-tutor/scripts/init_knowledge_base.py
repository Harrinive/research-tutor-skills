#!/usr/bin/env python3
"""Initialize a fresh research-tutor knowledge base from templates/.

Usage:
    python3 scripts/init_knowledge_base.py [--kb PATH]

Target resolution order:
    1. --kb PATH
    2. $RESEARCH_TUTOR_KB
    3. ~/.research-tutor/knowledge-base

Never overwrites existing files, so it is safe to re-run.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
EMPTY_DIRS = ("papers", "series", "concepts", "log")


def resolve_target(cli_kb: str | None) -> Path:
    if cli_kb:
        return Path(cli_kb).expanduser().resolve()
    env_kb = os.environ.get("RESEARCH_TUTOR_KB")
    if env_kb:
        return Path(env_kb).expanduser().resolve()
    return Path.home() / ".research-tutor" / "knowledge-base"


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a research-tutor knowledge base.")
    parser.add_argument("--kb", help="Target directory for the knowledge base")
    args = parser.parse_args()

    if not TEMPLATES.is_dir():
        print(f"ERROR: templates directory not found at {TEMPLATES}", file=sys.stderr)
        return 1

    target = resolve_target(args.kb)
    today = dt.date.today().isoformat()
    created: list[str] = []
    skipped: list[str] = []

    target.mkdir(parents=True, exist_ok=True)
    for subdir in EMPTY_DIRS:
        (target / subdir).mkdir(parents=True, exist_ok=True)

    for src in sorted(TEMPLATES.rglob("*.md")):
        rel = src.relative_to(TEMPLATES)
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            skipped.append(rel.as_posix())
            continue
        text = src.read_text(encoding="utf-8").replace("updated: YYYY-MM-DD", f"updated: {today}")
        dst.write_text(text, encoding="utf-8")
        created.append(rel.as_posix())

    print(f"Knowledge base ready at: {target}")
    if created:
        print("Created:", ", ".join(created))
    if skipped:
        print("Kept existing:", ", ".join(skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
