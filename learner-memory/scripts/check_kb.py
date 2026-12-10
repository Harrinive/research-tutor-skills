#!/usr/bin/env python3
"""Mechanical checks for the learner-memory knowledge base.

Usage:
    python3 scripts/check_kb.py [--kb PATH]

Checks: frontmatter types & required fields, line limits, L0 TOPICS.md <-> topics/
sync, domain integrity on L2 cards, [[wikilinks]], relative Markdown links, log
heading format, and CATALOG.md presence. Exits 1 on any ERROR.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kb_paths import parse_frontmatter, resolve_kb  # noqa: E402

# path prefix (relative to KB) -> (expected frontmatter type, max lines)
RULES = {
    "ME.md": ("learner-me", 60),
    "TOPICS.md": ("topics-index", 50),
    "topics/": ("topic", 100),
    "concepts/": ("concept", 60),
    "papers/": ("paper", 120),
}
VALID_TOPIC_LEVELS = {"none", "exposed", "working", "fluent", "mixed"}
VALID_CONCEPT_LEVELS = {"none", "exposed", "working", "fluent"}
VALID_PAPER_STATUSES = {"queued", "reading", "read", "discussed", "dropped"}
LOG_HEADING = re.compile(
    r"^## (\d{4}-\d{2}-\d{2}( to \d{4}-\d{2}-\d{2})?|date unknown[^·]*) · "
)


def rule_for(rel: str):
    for prefix, rule in RULES.items():
        if rel == prefix or (prefix.endswith("/") and rel.startswith(prefix)):
            return rule
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a learner-memory knowledge base.")
    parser.add_argument("--kb", help="Path to knowledge-base directory")
    args = parser.parse_args()

    kb = resolve_kb(args.kb)
    if not kb.is_dir():
        print(
            f"ERROR knowledge-base not found at {kb}. "
            "Run 'python3 scripts/init_kb.py' to initialize one.",
            file=sys.stderr,
        )
        return 1

    problems: list[tuple[str, str]] = []

    def report(level: str, path: str, msg: str) -> None:
        problems.append((level, f"{level} {path}: {msg}"))

    files = sorted(p for p in kb.rglob("*.md"))
    stems = {p.stem for p in files}
    topic_stems = {p.stem for p in (kb / "topics").glob("*.md")} if (kb / "topics").is_dir() else set()

    # Check required L0 & catalog files
    for req in ("ME.md", "TOPICS.md", "CATALOG.md"):
        if not (kb / req).is_file():
            report("ERROR", req, "missing required file")

    # Per-file checks
    for p in files:
        rel = p.relative_to(kb).as_posix()
        if rel == "CATALOG.md":
            continue
        text = p.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        rule = rule_for(rel)
        if rule:
            want, max_lines = rule
            if not fm:
                report("ERROR", rel, "missing YAML frontmatter")
            elif fm.get("type") != want:
                report("ERROR", rel, f"frontmatter type '{fm.get('type', '')}', expected '{want}'")
            n = text.count("\n")
            if max_lines and n > max_lines:
                report("WARN", rel, f"{n} lines, limit {max_lines}")

            if rel.startswith("topics/"):
                lvl = fm.get("level", "")
                if lvl not in VALID_TOPIC_LEVELS:
                    report("ERROR", rel, f"invalid topic level '{lvl}'")
                if fm.get("domain") != p.stem:
                    report("ERROR", rel, f"frontmatter domain '{fm.get('domain', '')}' must match stem '{p.stem}'")
            elif rel.startswith("concepts/"):
                lvl = fm.get("level", "")
                if lvl not in VALID_CONCEPT_LEVELS:
                    report("ERROR", rel, f"invalid concept level '{lvl}'")
                dom = fm.get("domain", "")
                if not dom:
                    report("ERROR", rel, "missing required 'domain' frontmatter")
                elif topic_stems and dom not in topic_stems:
                    report("ERROR", rel, f"domain '{dom}' has no matching topics/{dom}.md")
            elif rel.startswith("papers/"):
                st = fm.get("status", "")
                if st not in VALID_PAPER_STATUSES:
                    report("ERROR", rel, f"invalid paper status '{st}'")
                dom = fm.get("domain", "")
                if not dom:
                    report("ERROR", rel, "missing required 'domain' frontmatter")
                elif topic_stems and dom not in topic_stems:
                    report("ERROR", rel, f"domain '{dom}' has no matching topics/{dom}.md")

        # Ignore HTML comments when checking links
        text_no_comments = re.sub(r"<!--.*?-->", "", text, flags=re.S)

        # [[wikilinks]]
        for link in re.findall(r"\[\[([^\]|]+)\]\]", text_no_comments):
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", link):
                continue  # skip math like [[n, k, d]] or Zotero [[quote:ID]]
            if link not in stems:
                if rel.startswith("log/"):
                    report("WARN", rel, f"[[{link}]] has no file (fine if mentioned/awaiting weekly compile)")
                else:
                    report("ERROR", rel, f"broken wikilink [[{link}]]")

        # Relative Markdown links
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text_no_comments):
            if re.match(r"^[a-z]+:", target):
                continue
            if not (p.parent / target).exists():
                report("ERROR", rel, f"broken relative link ({target})")

    # Log heading format
    log_dir = kb / "log"
    if log_dir.is_dir():
        for p in sorted(log_dir.glob("*.md")):
            rel = p.relative_to(kb).as_posix()
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if line.startswith("## ") and not LOG_HEADING.match(line):
                    report("WARN", rel, f"line {i}: heading not 'YYYY-MM-DD · host · …'")

    # L0 TOPICS.md <-> topics/*.md sync
    topics_idx = kb / "TOPICS.md"
    if topics_idx.is_file():
        ttext = topics_idx.read_text(encoding="utf-8")
        tfm = parse_frontmatter(ttext)
        lo = tfm.get("last_organized", "")
        if not re.fullmatch(r"(never|\d{4}-\d{2}-\d{2})", lo):
            report("ERROR", "TOPICS.md", f"invalid frontmatter last_organized '{lo}'")
        # Ignore HTML comment blocks when checking listed topics
        clean = re.sub(r"<!--.*?-->", "", ttext, flags=re.S)
        listed = set(re.findall(r"^- \[\[([a-z0-9-]+)\]\]", clean, re.M))
        for stem in sorted(topic_stems - listed):
            report("ERROR", "TOPICS.md", f"does not list topics/{stem}.md")
        for stem in sorted(listed - topic_stems):
            report("ERROR", "TOPICS.md", f"lists missing topics/{stem}.md")

    for _, line in problems:
        print(line)
    errors = sum(1 for lvl, _ in problems if lvl == "ERROR")
    print(f"{len(files)} files checked in {kb}, {errors} errors, {len(problems) - errors} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
