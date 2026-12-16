#!/usr/bin/env python3
"""Initialize a fresh learner-memory knowledge base from templates/.

Usage:
    python3 scripts/init_kb.py [--kb PATH] [--local]

Never overwrites existing files, so it is safe to re-run.
"""
from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kb_paths import SKILL_DIR, resolve_kb  # noqa: E402

TEMPLATES = SKILL_DIR / "templates"
SUBDIRS = ("topics", "concepts", "papers", "log")


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a learner-memory knowledge base.")
    parser.add_argument("--kb", help="Target directory for the knowledge base")
    parser.add_argument("--local", action="store_true", help="Initialize at <skill-dir>/knowledge-base/")
    args = parser.parse_args()

    if not TEMPLATES.is_dir():
        print(f"ERROR: templates directory not found at {TEMPLATES}", file=sys.stderr)
        return 1

    target = resolve_kb(args.kb, prefer_local_create=args.local)
    today = dt.date.today().isoformat()
    created: list[str] = []
    skipped: list[str] = []

    target.mkdir(parents=True, exist_ok=True)
    for subdir in SUBDIRS:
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

    subprocess.run(
        [sys.executable, str(Path(__file__).resolve().parent / "build_catalog.py"), "--kb", str(target)],
        check=True,
    )

    print(f"Knowledge base ready at: {target}")
    if created:
        print("Created:", ", ".join(created))
    if skipped:
        print("Kept existing:", ", ".join(skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
