#!/usr/bin/env python3
"""Validate the portable research-tutor + guided-explanation + teaching-loop skill suite."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEACHING_LOOP = ROOT.parent / "teaching-loop"
SUITE = (
    ROOT,
    ROOT.parent / "guided-explanation",
    TEACHING_LOOP,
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
    TEACHING_LOOP: {
        "SKILL.md",
        "teach-me-framework.md",
        "references/judge.md",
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

PRIVATE_DIRS = (
    ROOT / "knowledge-base",
    TEACHING_LOOP / "loop-data",
)


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def is_private_data(path: Path) -> bool:
    for private_dir in PRIVATE_DIRS:
        if path == private_dir or private_dir in path.parents:
            return True
    return False


def smoke_test_teaching_loop() -> None:
    """Smoke-test teaching-loop start -> break -> score and mechanical CSV validation."""
    scripts = TEACHING_LOOP / "scripts"
    with tempfile.TemporaryDirectory(prefix="teaching-loop-test-") as tmp:
        tmp_path = Path(tmp)
        loop_dir = tmp_path / "loop-data"
        focus = tmp_path / "notes.md"
        focus.write_text("# Sample notes\n", encoding="utf-8")

        env = {**os.environ, "TEACHING_LOOP_DIR": str(loop_dir)}

        # 1. Verify paths.py 3-step resolution order without mutating repo files
        res_paths = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import os, sys, tempfile; from pathlib import Path; "
                    f"sys.path.insert(0, {str(scripts)!r}); import paths; "
                    "orig_skill = paths.SKILL; "
                    "os.environ.pop('TEACHING_LOOP_DIR', None); "
                    "td = Path(tempfile.mkdtemp()); "
                    "paths.SKILL = td; "
                    "assert paths.loop_root() == Path.home() / '.research-tutor' / 'teaching-loop'; "
                    "(td / 'loop-data').mkdir(); "
                    "assert paths.loop_root() == (td / 'loop-data').resolve(); "
                    "os.environ['TEACHING_LOOP_DIR'] = str(td / 'custom'); "
                    "assert paths.loop_root() == (td / 'custom').resolve(); "
                    "paths.SKILL = orig_skill"
                ),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if res_paths.returncode != 0:
            fail(f"teaching-loop paths.py resolution test failed: {res_paths.stderr or res_paths.stdout}")

        # 2. start -> transcript -> break
        st = subprocess.run(
            [sys.executable, str(scripts / "comm.py"), "start", "--focus", str(focus), "--tool", "other", "--topic", "smoke"],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if st.returncode != 0:
            fail(f"comm.py start failed: {st.stderr or st.stdout}")

        convs = sorted((loop_dir / "loop0" / "conversations").iterdir())
        if len(convs) != 1:
            fail(f"expected 1 conversation folder, got {len(convs)}")
        conv_name = convs[0].name
        (convs[0] / "transcript.md").write_text(
            "## Me\n\nExplain concept X.\n\n## AI\n\nHere is a short explanation of X.\n\n"
            "## Me\n\nSo X implies Y when Z holds.\n\n## AI\n\nExactly right.\n",
            encoding="utf-8",
        )

        br = subprocess.run(
            [sys.executable, str(scripts / "comm.py"), "break"],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if br.returncode != 0:
            fail(f"comm.py break failed: {br.stderr or br.stdout}")

        # 3. Valid judge CSVs (including notes column) -> score.py passes
        (loop_dir / "loop0" / "episodes.csv").write_text(
            "conv,request,mode,start_block,end_block,new_terms,repairs,resolved,understanding,retained,kept_ratio,notes\n"
            f'{conv_name},"Explain concept X",explain,1,4,1,0,accepted,2,1,,"restated cleanly"\n',
            encoding="utf-8",
        )
        (loop_dir / "loop0" / "review.csv").write_text(
            f"conv,overall\n{conv_name},5\n",
            encoding="utf-8",
        )
        sc = subprocess.run(
            [sys.executable, str(scripts / "score.py")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if sc.returncode != 0:
            fail(f"score.py failed on valid CSVs: {sc.stderr or sc.stdout}")
        if not (loop_dir / "loop0" / "episodes_scored.csv").is_file():
            fail("score.py did not write loop0/episodes_scored.csv")
        if not (loop_dir / "teaching" / "progress.csv").is_file():
            fail("score.py did not write teaching/progress.csv")

        # 4. Malformed judge CSV (bad conv & bad mode) -> score.py must fail loudly
        (loop_dir / "loop0" / "episodes.csv").write_text(
            "conv,request,mode,start_block,end_block,new_terms,repairs,resolved,understanding,retained,kept_ratio,notes\n"
            'wrong_conv,"Explain X",bogus,1,4,1,0,accepted,2,1,,\n',
            encoding="utf-8",
        )
        bad = subprocess.run(
            [sys.executable, str(scripts / "score.py")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if bad.returncode == 0:
            fail("score.py should fail on invalid conv/mode instead of silently succeeding")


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
            if is_private_data(path):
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
                if is_private_data(target):
                    fail(
                        f"relative link {link!r} in {path.relative_to(ROOT.parent)} "
                        "points into private learner data directory"
                    )
                if not target.exists():
                    fail(f"broken relative link {link!r} in {path.relative_to(ROOT.parent)}")
                if not any(target == d or d in target.parents for d in SUITE):
                    fail(
                        f"relative link {link!r} in {path.relative_to(ROOT.parent)} "
                        "points outside published suite"
                    )

    # Smoke-test research-tutor templates end-to-end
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

    # Smoke-test teaching-loop scripts end-to-end
    smoke_test_teaching_loop()

    print("PASS: portable research-tutor + guided-explanation + teaching-loop static & smoke checks")


if __name__ == "__main__":
    main()
