#!/usr/bin/env python3
"""Validate the portable research-tutor + guided-explanation skill suite."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITE = (
    ROOT,
    ROOT.parent / "guided-explanation",
    ROOT.parent / "teaching-loop",
)

REQUIRED = {
    ROOT: {
        "SKILL.md",
        "knowledge-base-schema.md",
        "weekly-organizing.md",
        "references/onboarding.md",
        "references/capture.md",
        "references/zotero.md",
        "templates/INDEX.md",
        "templates/learner/profile.md",
        "templates/learner/teaching-preferences.md",
        "templates/learner/stuck-points.md",
        "scripts/check_knowledge_base.py",
        "scripts/init_knowledge_base.py",
        "scripts/validate_portability.py",
    },
    ROOT.parent / "guided-explanation": {
        "SKILL.md",
    },
    ROOT.parent / "teaching-loop": {
        "SKILL.md",
        "teach-me-framework.md",
        "references/recording.md",
        "templates/current.md",
        "templates/changelog.md",
        "scripts/comm.py",
        "scripts/score.py",
        "scripts/plot_progress.py",
        "scripts/paths.py",
    },
}

# Personal or private-setup tokens that must never appear in published skill files.
FORBIDDEN_PERSONAL = re.compile(
    r"\b(?:Harry|Northwestern|Chicago)\b|\[stated 2026-11-\d\d\]|\[stated 2026-12-\d\d\]|PUBLISHING\.md",
)


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def is_private_kb(path: Path) -> bool:
    try:
        rel = path.relative_to(ROOT)
    except ValueError:
        return False
    return bool(rel.parts) and rel.parts[0] == "knowledge-base"


def main() -> None:
    for directory, names in REQUIRED.items():
        for name in names:
            if not (directory / name).is_file():
                fail(f"missing {directory.name}/{name}")

    for directory in SUITE:
        skill = directory / "SKILL.md"
        text = skill.read_text(encoding="utf-8")
        if not re.search(r"^name:\s*[-a-z0-9]+$", text, re.M):
            fail(f"invalid name frontmatter: {skill}")

    for directory in SUITE:
        for path in sorted(directory.rglob("*.md")):
            if is_private_kb(path):
                continue
            content = path.read_text(encoding="utf-8")
            match = FORBIDDEN_PERSONAL.search(content)
            if match:
                fail(
                    f"personal or private-repo token {match.group(0)!r} in "
                    f"{path.relative_to(ROOT.parent)}"
                )
            for link in re.findall(r"\[[^\]]+\]\(([^)#\s]+)(?:#[^)]*)?\)", content):
                if link.startswith(("http://", "https://", "mailto:", "file://", "conversation://")):
                    continue
                target = (path.parent / link).resolve()
                if is_private_kb(target):
                    fail(
                        f"relative link {link!r} in {path.relative_to(ROOT.parent)} "
                        "points into private knowledge-base/"
                    )
                if not target.exists():
                    fail(f"broken relative link {link!r} in {path.relative_to(ROOT.parent)}")
                if not any(target == d or d in target.parents for d in SUITE):
                    fail(
                        f"relative link {link!r} in {path.relative_to(ROOT.parent)} "
                        "points outside published suite"
                    )

    # Smoke-test templates end-to-end with init_knowledge_base.py + check_knowledge_base.py
    with tempfile.TemporaryDirectory(prefix="research-tutor-kb-test-") as tmp:
        kb_dir = Path(tmp) / "kb"
        init_res = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "init_knowledge_base.py"), "--kb", str(kb_dir)],
            capture_output=True,
            text=True,
            check=False,
        )
        if init_res.returncode != 0:
            fail(f"init_knowledge_base.py failed: {init_res.stderr or init_res.stdout}")
        check_res = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_knowledge_base.py"), "--kb", str(kb_dir)],
            capture_output=True,
            text=True,
            check=False,
        )
        if check_res.returncode != 0:
            fail(f"check_knowledge_base.py failed on fresh KB: {check_res.stdout}{check_res.stderr}")
        if "0 errors, 0 warnings" not in check_res.stdout:
            fail(f"fresh KB should have 0 errors and 0 warnings, got: {check_res.stdout.strip()}")

    print("PASS: portable research-tutor + guided-explanation + teaching-loop static & template checks")


if __name__ == "__main__":
    main()
