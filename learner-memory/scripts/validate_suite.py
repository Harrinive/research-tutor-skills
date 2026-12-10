#!/usr/bin/env python3
"""Validate the portable learner-memory + guided-explanation + teaching-loop skill suite."""
from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # learner-memory
GUIDED = ROOT.parent / "guided-explanation"
TEACHING_LOOP = ROOT.parent / "teaching-loop"
SUITE = (ROOT, GUIDED, TEACHING_LOOP)

REQUIRED = {
    ROOT: {
        "SKILL.md",
        "schema.md",
        "weekly-compile.md",
        "references/onboarding.md",
        "references/capture.md",
        "references/zotero.md",
        "templates/ME.md",
        "templates/TOPICS.md",
        "scripts/kb_paths.py",
        "scripts/init_kb.py",
        "scripts/build_catalog.py",
        "scripts/check_kb.py",
        "scripts/validate_suite.py",
    },
    GUIDED: {
        "SKILL.md",
    },
    TEACHING_LOOP: {
        "SKILL.md",
        "references/judge.md",
        "references/metrics.md",
        "templates/current.md",
        "templates/changelog.md",
        "scripts/paths.py",
        "scripts/comm.py",
        "scripts/score.py",
        "scripts/plot_progress.py",
    },
}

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


def smoke_test_learner_memory() -> None:
    """Smoke-test init_kb -> L1/L2 creation -> build_catalog -> check_kb."""
    scripts = ROOT / "scripts"
    with tempfile.TemporaryDirectory(prefix="learner-memory-test-") as tmp:
        kb_dir = Path(tmp) / "kb"
        res = subprocess.run(
            [sys.executable, str(scripts / "init_kb.py"), "--kb", str(kb_dir)],
            capture_output=True, text=True, check=False,
        )
        if res.returncode != 0:
            fail(f"init_kb.py failed: {res.stderr or res.stdout}")
        chk = subprocess.run(
            [sys.executable, str(scripts / "check_kb.py"), "--kb", str(kb_dir)],
            capture_output=True, text=True, check=False,
        )
        if chk.returncode != 0 or "0 errors, 0 warnings" not in chk.stdout:
            fail(f"fresh KB check failed: {chk.stdout}{chk.stderr}")

        # Add L1 topic + L2 concept + L2 paper and verify catalog + domain integrity
        (kb_dir / "topics" / "sample-domain.md").write_text(
            "---\ntype: topic\ndomain: sample-domain\nlevel: working\nupdated: 2026-01-01\n---\n"
            "# Sample domain\n\n## Subtopics\n- [[sample-concept]] (`working`) from [[smith2024-sample]].\n",
            encoding="utf-8",
        )
        (kb_dir / "concepts" / "sample-concept.md").write_text(
            "---\ntype: concept\ndomain: sample-domain\nlevel: working\npapers: [\"[[smith2024-sample]]\"]\n"
            "related: []\nlast_practiced: 2026-01-01\nupdated: 2026-01-01\n---\n# Sample concept\n",
            encoding="utf-8",
        )
        (kb_dir / "papers" / "smith2024-sample.md").write_text(
            "---\ntype: paper\ndomain: sample-domain\ntitle: Sample\nauthors: Smith\nyear: 2024\n"
            "venue: Preprint\nstatus: reading\nposition: \"Sec. 1\"\nconcepts: [\"[[sample-concept]]\"]\n"
            "updated: 2026-01-01\n---\n# Smith 2024\n",
            encoding="utf-8",
        )
        (kb_dir / "TOPICS.md").write_text(
            "---\ntype: topics-index\nlast_organized: 2026-01-02\n---\n# Topics map (L0)\n\n"
            "## Domains\n- [[sample-domain]] (`topics/sample-domain.md`) — working · active 2026-01 · sample\n",
            encoding="utf-8",
        )
        cat = subprocess.run(
            [sys.executable, str(scripts / "build_catalog.py"), "--kb", str(kb_dir)],
            capture_output=True, text=True, check=False,
        )
        if cat.returncode != 0:
            fail(f"build_catalog.py failed: {cat.stderr or cat.stdout}")
        catalog_text = (kb_dir / "CATALOG.md").read_text(encoding="utf-8")
        if "sample-domain" not in catalog_text or "smith2024-sample" not in catalog_text:
            fail("CATALOG.md missing expected entries")
        chk2 = subprocess.run(
            [sys.executable, str(scripts / "check_kb.py"), "--kb", str(kb_dir)],
            capture_output=True, text=True, check=False,
        )
        if chk2.returncode != 0 or "0 errors, 0 warnings" not in chk2.stdout:
            fail(f"populated KB check failed: {chk2.stdout}{chk2.stderr}")


def smoke_test_teaching_loop() -> None:
    """Smoke-test paths, comm.py (dedup + merge + no jsonl copy), and score.py (anchored E + validation)."""
    scripts = TEACHING_LOOP / "scripts"
    with tempfile.TemporaryDirectory(prefix="teaching-loop-test-") as tmp:
        tmp_path = Path(tmp)
        loop_dir = tmp_path / "loop-data"
        env = {**os.environ, "TEACHING_LOOP_DIR": str(loop_dir)}

        # 1. Verify paths.py 3-step resolution order
        res_paths = subprocess.run(
            [
                sys.executable, "-c",
                (
                    "import os, sys, tempfile; from pathlib import Path; "
                    f"sys.path.insert(0, {str(scripts)!r}); import paths; "
                    "orig = paths.SKILL; os.environ.pop('TEACHING_LOOP_DIR', None); "
                    "td = Path(tempfile.mkdtemp()); paths.SKILL = td; "
                    "assert paths.loop_root() == (Path.home() / '.learner-memory' / 'teaching-loop').resolve(); "
                    "(td / 'loop-data').mkdir(); "
                    "assert paths.loop_root() == (td / 'loop-data').resolve(); "
                    "os.environ['TEACHING_LOOP_DIR'] = str(td / 'custom'); "
                    "assert paths.loop_root() == (td / 'custom').resolve(); "
                    "paths.SKILL = orig"
                ),
            ],
            capture_output=True, text=True, check=False,
        )
        if res_paths.returncode != 0:
            fail(f"paths.py resolution test failed: {res_paths.stderr or res_paths.stdout}")

        # 2. Create synthetic Antigravity JSONL with duplicate USER_INPUT and split PLANNER_RESPONSE
        fake_jsonl = tmp_path / "fake_gemini.jsonl"
        events = [
            {"type": "USER_INPUT", "content": "<USER_REQUEST>Explain X</USER_REQUEST>"},
            {"type": "USER_INPUT", "content": "<USER_REQUEST>Explain X</USER_REQUEST>"},  # duplicate!
            {"type": "PLANNER_RESPONSE", "content": "Working on X..."},
            {"type": "PLANNER_RESPONSE", "content": "Here is X in plain terms."},
            {"type": "USER_INPUT", "content": "<USER_REQUEST>So X implies Y when Z holds.</USER_REQUEST>"},
            {"type": "PLANNER_RESPONSE", "content": "Exactly right."},
        ]
        fake_jsonl.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")

        st = subprocess.run(
            [sys.executable, str(scripts / "comm.py"), "start", "--topic", "smoke test",
             "--tool", "gemini", "--transcript", str(fake_jsonl)],
            env=env, capture_output=True, text=True, check=False,
        )
        if st.returncode != 0:
            fail(f"comm.py start failed: {st.stderr or st.stdout}")

        br = subprocess.run(
            [sys.executable, str(scripts / "comm.py"), "break"],
            env=env, capture_output=True, text=True, check=False,
        )
        if br.returncode != 0:
            fail(f"comm.py break failed: {br.stderr or br.stdout}")

        convs = sorted((loop_dir / "loop0" / "conversations").iterdir())
        if len(convs) != 1:
            fail(f"expected 1 conversation folder, got {len(convs)}")
        conv0 = convs[0]
        if (conv0 / "transcript.jsonl").exists():
            fail("comm.py should NOT copy raw transcript.jsonl into loop-data")
        if (loop_dir / "loop0" / "initial").exists() or (loop_dir / "loop0" / "final").exists():
            fail("comm.py should NOT create initial/ or final/ snapshots")
        t_md = (conv0 / "transcript.md").read_text(encoding="utf-8")
        if t_md.count("## Me") != 2 or t_md.count("## AI") != 2:
            fail(f"expected 2 Me + 2 AI merged blocks, got:\n{t_md}")

        # 3. Score Loop 0 (5 episodes to establish baseline), then add Loop 1 and verify Loop 0 E does NOT shift!
        ep0_rows = [
            f'{conv0.name},"Req 1",1,2,1,0,accepted,2,1,"strong"',
            f'{conv0.name},"Req 2",1,2,3,1,accepted,1,,"weak"',
            f'{conv0.name},"Req 3",3,4,1,0,accepted,2,1,"applied"',
            f'{conv0.name},"Req 4",1,4,4,2,partly,0,0,"confused"',
            f'{conv0.name},"Req 5",3,4,2,0,accepted,2,,"clean"',
        ]
        (loop_dir / "loop0" / "episodes.csv").write_text(
            "conv,request,start_block,end_block,new_terms,repairs,resolved,understanding,retained,notes\n"
            + "\n".join(ep0_rows) + "\n",
            encoding="utf-8",
        )
        (loop_dir / "loop0" / "review.csv").write_text(f"conv,overall\n{conv0.name},4\n", encoding="utf-8")

        sc0 = subprocess.run([sys.executable, str(scripts / "score.py")], env=env, capture_output=True, text=True, check=False)
        if sc0.returncode != 0:
            fail(f"score.py failed on loop0: {sc0.stderr or sc0.stdout}")
        with open(loop_dir / "teaching" / "progress.csv", newline="", encoding="utf-8") as fh:
            e0_before = list(csv.DictReader(fh))[0]["E"]

        # Add Loop 1 with better performance and confirm Loop 0's E stays identical (no retroactive drift)
        subprocess.run(
            [sys.executable, str(scripts / "comm.py"), "start", "--topic", "loop1",
             "--tool", "gemini", "--transcript", str(fake_jsonl)],
            env=env, capture_output=True, text=True, check=True,
        )
        subprocess.run([sys.executable, str(scripts / "comm.py"), "break"], env=env, capture_output=True, text=True, check=True)
        conv1 = sorted((loop_dir / "loop1" / "conversations").iterdir())[0]
        (loop_dir / "loop1" / "episodes.csv").write_text(
            "conv,request,start_block,end_block,new_terms,repairs,resolved,understanding,retained,notes\n"
            f'{conv1.name},"Req A",3,4,1,0,accepted,2,1,"great"\n',
            encoding="utf-8",
        )
        (loop_dir / "loop1" / "review.csv").write_text(f"conv,overall\n{conv1.name},5\n", encoding="utf-8")

        sc1 = subprocess.run([sys.executable, str(scripts / "score.py")], env=env, capture_output=True, text=True, check=False)
        if sc1.returncode != 0:
            fail(f"score.py failed on loop1: {sc1.stderr or sc1.stdout}")
        with open(loop_dir / "teaching" / "progress.csv", newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        if rows[0]["E"] != e0_before:
            fail(f"Loop 0 E drifted retroactively: {e0_before} -> {rows[0]['E']}")
        if float(rows[1]["E"]) <= float(rows[0]["E"]):
            fail(f"Expected better Loop 1 E > Loop 0 E, got {rows[1]['E']} vs {rows[0]['E']}")

        # 4. Malformed judge CSV -> score.py must fail loudly
        (loop_dir / "loop1" / "episodes.csv").write_text(
            "conv,request,start_block,end_block,new_terms,repairs,resolved,understanding,retained,notes\n"
            f'{conv1.name},"Bad",1,4,1,0,accepted,9,,\n',
            encoding="utf-8",
        )
        bad = subprocess.run([sys.executable, str(scripts / "score.py")], env=env, capture_output=True, text=True, check=False)
        if bad.returncode == 0:
            fail("score.py should fail on invalid understanding value 9")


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
                fail(f"personal or private-repo token {match.group(0)!r} in {path.relative_to(ROOT.parent)}")
            for link in re.findall(r"\[[^\]]+\]\(([^)#\s]+)(?:#[^)]*)?\)", content):
                if link.startswith(("http://", "https://", "mailto:", "file://", "conversation://")):
                    continue
                target = (path.parent / link).resolve()
                if is_private_data(target):
                    fail(f"relative link {link!r} in {path.relative_to(ROOT.parent)} points into private data")
                if not target.exists():
                    fail(f"broken relative link {link!r} in {path.relative_to(ROOT.parent)}")
                if not any(target == d or d in target.parents for d in SUITE):
                    fail(f"relative link {link!r} in {path.relative_to(ROOT.parent)} points outside published suite")

    smoke_test_learner_memory()
    smoke_test_teaching_loop()
    print("PASS: portable learner-memory + guided-explanation + teaching-loop static & smoke checks")


if __name__ == "__main__":
    main()
