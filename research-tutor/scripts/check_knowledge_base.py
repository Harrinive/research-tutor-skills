#!/usr/bin/env python3
"""Mechanical checks for the research-tutor knowledge base.

Usage:
    python3 scripts/check_knowledge_base.py [--kb PATH]

KB resolution order:
    1. --kb PATH
    2. $RESEARCH_TUTOR_KB
    3. <skill-dir>/knowledge-base (if it exists)
    4. ~/.research-tutor/knowledge-base

Prints one line per problem and exits 1 if any ERROR was found.
Checks: frontmatter type, size limits, INDEX <-> files, [[links]],
relative Markdown links, log heading format, Last organized line.
Judgments (levels, evidence) are not checked here; see weekly-organizing.md.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# path prefix (relative to KB) -> (expected frontmatter type, max lines)
RULES = {
    "learner/profile.md": ("learner-profile", 80),
    "learner/stuck-points.md": ("stuck-points", None),
    "learner/teaching-preferences.md": ("teaching-preferences", 60),
    "papers/": ("paper", 120),
    "concepts/": ("concept", 60),
    "series/": ("series", 60),
}
LOG_HEADING = re.compile(
    r"^## (\d{4}-\d{2}-\d{2}( to \d{4}-\d{2}-\d{2})?|date unknown[^·]*) · "
)


def resolve_kb(cli_kb: str | None) -> Path:
    if cli_kb:
        return Path(cli_kb).expanduser().resolve()
    env_kb = os.environ.get("RESEARCH_TUTOR_KB")
    if env_kb:
        return Path(env_kb).expanduser().resolve()
    local_kb = ROOT / "knowledge-base"
    if local_kb.is_dir():
        return local_kb
    return Path.home() / ".research-tutor" / "knowledge-base"


def rule_for(rel: str):
    for prefix, rule in RULES.items():
        if rel == prefix or (prefix.endswith("/") and rel.startswith(prefix)):
            return rule
    return None


def frontmatter_type(text: str) -> str | None:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    t = re.search(r"^type:\s*(\S+)", m.group(1), re.M)
    return t.group(1) if t else ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a research-tutor knowledge base.")
    parser.add_argument("--kb", help="Path to knowledge-base directory")
    args = parser.parse_args()

    kb = resolve_kb(args.kb)
    if not kb.is_dir():
        print(
            f"ERROR knowledge-base not found at {kb}. "
            "Run 'python3 scripts/init_knowledge_base.py' to initialize one.",
            file=sys.stderr,
        )
        return 1

    problems: list[tuple[str, str]] = []

    def report(level: str, path: str, msg: str) -> None:
        problems.append((level, f"{level} {path}: {msg}"))

    files = sorted(p for p in kb.rglob("*.md"))
    stems = {p.stem for p in files}
    rels = {p.relative_to(kb).as_posix() for p in files}

    # per-file checks
    for p in files:
        rel = p.relative_to(kb).as_posix()
        text = p.read_text(encoding="utf-8")
        rule = rule_for(rel)
        if rule:
            want, max_lines = rule
            got = frontmatter_type(text)
            if got is None:
                report("ERROR", rel, "missing YAML frontmatter")
            elif got != want:
                report("ERROR", rel, f"frontmatter type '{got}', expected '{want}'")
            n = text.count("\n")
            if max_lines and n > max_lines:
                report("WARN", rel, f"{n} lines, limit {max_lines}")
        for link in re.findall(r"\[\[([^\]|]+)\]\]", text):
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", link):
                continue  # math like [[n, k, d]] or Zotero quote anchors, not file links
            if link not in stems:
                report(
                    "WARN",
                    rel,
                    f"[[{link}]] has no file (fine if a paper awaits the weekly pass)",
                )
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
            if re.match(r"^[a-z]+:", target):
                continue
            if not (p.parent / target).exists():
                report("ERROR", rel, f"broken link ({target})")

    # log headings
    log_dir = kb / "log"
    if log_dir.is_dir():
        for p in sorted(log_dir.glob("*.md")):
            rel = p.relative_to(kb).as_posix()
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if line.startswith("## ") and not LOG_HEADING.match(line):
                    report("WARN", rel, f"line {i}: heading not 'YYYY-MM-DD · host · …'")

    # INDEX consistency
    index = kb / "INDEX.md"
    if not index.exists():
        report("ERROR", "INDEX.md", "missing")
    else:
        itext = index.read_text(encoding="utf-8")
        listed = set(re.findall(r"^- (\S+\.md) — ", itext, re.M))
        for rel in sorted(rels - listed - {"INDEX.md"}):
            report("ERROR", "INDEX.md", f"does not list {rel}")
        for rel in sorted(listed - rels):
            report("ERROR", "INDEX.md", f"lists missing file {rel}")
        if not re.search(r"^Last organized: (never.*|\d{4}-\d{2}-\d{2})$", itext, re.M):
            report("ERROR", "INDEX.md", "no valid 'Last organized:' line")

    for _, line in problems:
        print(line)
    errors = sum(1 for lvl, _ in problems if lvl == "ERROR")
    print(f"{len(files)} files checked in {kb}, {errors} errors, {len(problems) - errors} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
