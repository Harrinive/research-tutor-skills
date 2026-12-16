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
        "templates/rules.md",
        "templates/changelog.md",
        "scripts/paths.py",
        "scripts/session.py",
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
    """Smoke-test init_kb -> L1/L2 creation -> build_catalog (with DOI/arXiv) -> check_kb."""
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

        # Verify orphan domain is caught even when topics/ is empty
        orphan = kb_dir / "concepts" / "orphan-concept.md"
        orphan.write_text(
            "---\ntype: concept\ndomain: missing-domain\nlevel: working\nlast_practiced: 2026-01-01\nupdated: 2026-01-01\n---\n# Orphan\n",
            encoding="utf-8",
        )
        chk_orphan = subprocess.run(
            [sys.executable, str(scripts / "check_kb.py"), "--kb", str(kb_dir)],
            capture_output=True, text=True, check=False,
        )
        if chk_orphan.returncode == 0 or "no matching topics/missing-domain.md" not in chk_orphan.stdout:
            fail(f"check_kb.py should catch missing domain even when topics/ is empty: {chk_orphan.stdout}")
        orphan.unlink()

        # Add L1 topic + L2 concept + L2 paper (with DOI & arXiv) and verify catalog + domain integrity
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
            "venue: Preprint\ndoi: 10.1234/sample\narxiv: 2401.00001\n"
            "status: reading\nposition: \"Sec. 1\"\nconcepts: [\"[[sample-concept]]\"]\n"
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
        for expected in ("sample-domain", "smith2024-sample", "doi:10.1234/sample", "arxiv:2401.00001"):
            if expected not in catalog_text:
                fail(f"CATALOG.md missing expected entry {expected!r}")
        chk2 = subprocess.run(
            [sys.executable, str(scripts / "check_kb.py"), "--kb", str(kb_dir)],
            capture_output=True, text=True, check=False,
        )
        if chk2.returncode != 0 or "0 errors, 0 warnings" not in chk2.stdout:
            fail(f"populated KB check failed: {chk2.stdout}{chk2.stderr}")


def smoke_test_teaching_loop() -> None:
    """Smoke-test paths, session.py (read-only status, multi-chat, dedup/merge), and score.py (zero-drift E, judge.csv, health)."""
    scripts = TEACHING_LOOP / "scripts"
    with tempfile.TemporaryDirectory(prefix="teaching-loop-test-") as tmp:
        tmp_path = Path(tmp)
        loop_dir = tmp_path / "loop-data"
        env = {**os.environ, "TEACHING_LOOP_DIR": str(loop_dir)}

        # 1. Verify paths.py 4-step resolution order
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
                    "os.environ['TEACHING_LOOP_DIR'] = str(td / 'env-dir'); "
                    "assert paths.loop_root() == (td / 'env-dir').resolve(); "
                    "assert paths.loop_root(str(td / 'cli-dir')) == (td / 'cli-dir').resolve(); "
                    "paths.SKILL = orig"
                ),
            ],
            capture_output=True, text=True, check=False,
        )
        if res_paths.returncode != 0:
            fail(f"paths.py resolution test failed: {res_paths.stderr or res_paths.stdout}")

        # 2. Verify session.py status is strictly read-only on a non-existent dir
        fresh_dir = tmp_path / "never-created"
        ro = subprocess.run(
            [sys.executable, str(scripts / "session.py"), "status", "--loop-dir", str(fresh_dir)],
            capture_output=True, text=True, check=False,
        )
        if ro.returncode != 0 or fresh_dir.exists():
            fail(f"session.py status should be read-only without creating directories: {ro.stdout}{ro.stderr}")

        # 3. Create two synthetic Antigravity JSONLs (testing concurrent multi-chat + dedup/merge)
        fake_a = tmp_path / "fake_a.jsonl"
        events_a = [
            {"type": "USER_INPUT", "content": "<USER_REQUEST>Explain X</USER_REQUEST>"},
            {"type": "USER_INPUT", "content": "<USER_REQUEST>Explain X</USER_REQUEST>"},  # duplicate!
            {"type": "PLANNER_RESPONSE", "content": "Working on X..."},
            {"type": "PLANNER_RESPONSE", "content": "Here is X in plain terms."},
            {"type": "USER_INPUT", "content": "<USER_REQUEST>So X implies Y when Z holds.</USER_REQUEST>"},
            {"type": "PLANNER_RESPONSE", "content": "Exactly right."},
        ]
        fake_a.write_text("\n".join(json.dumps(e) for e in events_a) + "\n", encoding="utf-8")

        fake_b = tmp_path / "fake_b.jsonl"
        events_b = [
            {"type": "USER_INPUT", "content": "<USER_REQUEST>Explain W</USER_REQUEST>"},
            {"type": "PLANNER_RESPONSE", "content": "W is a concise second chat."},
        ]
        fake_b.write_text("\n".join(json.dumps(e) for e in events_b) + "\n", encoding="utf-8")

        st_a = subprocess.run(
            [sys.executable, str(scripts / "session.py"), "start", "--topic", "chat a",
             "--tool", "gemini", "--conv-id", "conv-a", "--transcript", str(fake_a)],
            env=env, capture_output=True, text=True, check=False,
        )
        if st_a.returncode != 0:
            fail(f"session.py start (chat a) failed: {st_a.stderr or st_a.stdout}")
        if "Status: Calibrating teaching rules v0: recording chat #1 of ~2–4" not in st_a.stdout:
            fail(f"unexpected session.py status line: {st_a.stdout!r}")
        if not (loop_dir / "teaching" / "rules.md").is_file():
            fail("expected teaching/rules.md to be initialized")

        # Start concurrent chat B without cutting off chat A
        st_b = subprocess.run(
            [sys.executable, str(scripts / "session.py"), "start", "--topic", "chat b",
             "--tool", "gemini", "--conv-id", "conv-b", "--transcript", str(fake_b)],
            env=env, capture_output=True, text=True, check=False,
        )
        if st_b.returncode != 0 or "2 chats recording" not in st_b.stdout:
            fail(f"concurrent multi-chat start failed: {st_b.stdout}{st_b.stderr}")

        # Verify legacy current.md + legacy state.json (single conv / interactions) migrate cleanly
        legacy_dir = tmp_path / "legacy-loop"
        (legacy_dir / "teaching").mkdir(parents=True)
        (legacy_dir / "teaching" / "current.md").write_text("# How to teach me (v2)\nCustom rule\n", encoding="utf-8")
        (legacy_dir / "loop0" / "conversations" / "01_gemini_2026-01-01_old").mkdir(parents=True)
        (legacy_dir / "loop0" / "loop.json").write_text('{"loop": 0, "topic": "old", "opened": "2026-01-01T00:00"}\n', encoding="utf-8")
        (legacy_dir / "state.json").write_text(json.dumps({
            "loop": 0, "loop_open": True, "topic": "old",
            "conv": {"dir": "loop0/conversations/01_gemini_2026-01-01_old", "tool": "gemini", "conv_id": "old", "transcript": str(fake_b)},
            "interactions": 3,
        }), encoding="utf-8")
        leg_st = subprocess.run(
            [sys.executable, str(scripts / "session.py"), "status", "--loop-dir", str(legacy_dir)],
            capture_output=True, text=True, check=False,
        )
        if leg_st.returncode != 0 or "Calibrating teaching rules v2: recording chat #1" not in leg_st.stdout:
            fail(f"legacy state.json/current.md read failed: {leg_st.stdout}{leg_st.stderr}")
        leg_br = subprocess.run(
            [sys.executable, str(scripts / "session.py"), "break", "--loop-dir", str(legacy_dir)],
            capture_output=True, text=True, check=False,
        )
        if leg_br.returncode != 0 or not (legacy_dir / "teaching" / "rules.md").is_file() or (legacy_dir / "teaching" / "current.md").exists():
            fail(f"legacy current.md -> rules.md migration on break failed: {leg_br.stdout}{leg_br.stderr}")

        # Close loop0 (both concurrent chats A & B should be saved)
        br = subprocess.run(
            [sys.executable, str(scripts / "session.py"), "break"],
            env=env, capture_output=True, text=True, check=False,
        )
        if br.returncode != 0:
            fail(f"session.py break failed: {br.stderr or br.stdout}")

        convs = sorted((loop_dir / "loop0" / "conversations").iterdir())
        if len(convs) != 2:
            fail(f"expected 2 concurrent conversation folders, got {len(convs)}")
        conv0, conv_b = convs[0], convs[1]
        for c in convs:
            if (c / "transcript.jsonl").exists():
                fail("session.py should NOT copy raw transcript.jsonl into loop-data")
        if (loop_dir / "loop0" / "initial").exists() or (loop_dir / "loop0" / "final").exists():
            fail("session.py should NOT create initial/ or final/ snapshots")
        t_md = (conv0 / "transcript.md").read_text(encoding="utf-8")
        if t_md.count("## Me") != 2 or t_md.count("## AI") != 2:
            fail(f"expected 2 Me + 2 AI merged blocks in chat A, got:\n{t_md}")
        if (conv_b / "transcript.md").read_text(encoding="utf-8").count("## Me") != 1:
            fail("expected 1 Me block in concurrent chat B")

        # 4. Score Loop 0 (5 episodes with ZERO repairs variance -> tests zero-drift fallback!)
        ep0_rows = [
            f'{conv0.name},"Req 1",1,2,1,0,accepted,2,1,"strong"',
            f'{conv0.name},"Req 2",1,2,3,0,accepted,1,,"weak"',
            f'{conv0.name},"Req 3",3,4,1,0,accepted,2,1,"applied"',
            f'{conv0.name},"Req 4",1,4,4,0,partly,0,0,"confused"',
            f'{conv_b.name},"Req 5",1,2,2,0,accepted,2,,"clean"',
        ]
        (loop_dir / "loop0" / "episodes.csv").write_text(
            "conv,request,start_block,end_block,new_terms,repairs,resolved,understanding,retained,notes\n"
            + "\n".join(ep0_rows) + "\n",
            encoding="utf-8",
        )
        (loop_dir / "loop0" / "judge.csv").write_text(
            f"conv,overall\n{conv0.name},4\n{conv_b.name},5\n", encoding="utf-8",
        )
        (conv0 / "self_review.md").write_text("| Overall | 4 |\n", encoding="utf-8")
        (conv_b / "self_review.md").write_text("| Overall | 5 |\n", encoding="utf-8")

        sc0 = subprocess.run([sys.executable, str(scripts / "score.py"), "--loop-dir", str(loop_dir)],
                             capture_output=True, text=True, check=False)
        if sc0.returncode != 0:
            fail(f"score.py failed on loop0: {sc0.stderr or sc0.stdout}")
        with open(loop_dir / "teaching" / "progress.csv", newline="", encoding="utf-8") as fh:
            row0 = list(csv.DictReader(fh))[0]
        e0_before = row0["E"]
        if row0["episodes"] != "5" or row0["self_rating"] != "4.5" or row0["judge_rating"] != "4.5":
            fail(f"unexpected progress.csv columns/values: {row0}")

        # Add Loop 1 with repairs=2 (tests that baseline repairs std=0 does NOT cause retroactive drift!)
        subprocess.run(
            [sys.executable, str(scripts / "session.py"), "start", "--loop-dir", str(loop_dir),
             "--topic", "loop1", "--tool", "gemini", "--transcript", str(fake_a)],
            capture_output=True, text=True, check=True,
        )
        subprocess.run(
            [sys.executable, str(scripts / "session.py"), "break", "--loop-dir", str(loop_dir)],
            capture_output=True, text=True, check=True,
        )
        conv1 = sorted((loop_dir / "loop1" / "conversations").iterdir())[0]
        (loop_dir / "loop1" / "episodes.csv").write_text(
            "conv,request,start_block,end_block,new_terms,repairs,resolved,understanding,retained,notes\n"
            f'{conv1.name},"Req A",3,4,1,2,accepted,1,0,"repairs"\n',
            encoding="utf-8",
        )
        # Also exercise legacy review.csv fallback on loop1
        (loop_dir / "loop1" / "review.csv").write_text(f"conv,overall\n{conv1.name},3\n", encoding="utf-8")

        sc1 = subprocess.run([sys.executable, str(scripts / "score.py"), "--loop-dir", str(loop_dir)],
                             capture_output=True, text=True, check=False)
        if sc1.returncode != 0:
            fail(f"score.py failed on loop1: {sc1.stderr or sc1.stdout}")
        with open(loop_dir / "teaching" / "progress.csv", newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        if rows[0]["E"] != e0_before:
            fail(f"Loop 0 E drifted retroactively when baseline repairs std==0: {e0_before} -> {rows[0]['E']}")
        if float(rows[1]["E"]) >= float(rows[0]["E"]):
            fail(f"Expected worse Loop 1 (repairs=2) E < Loop 0 E, got {rows[1]['E']} vs {rows[0]['E']}")

        # 5. Verify rules.md health check warns on missing version snapshot
        (loop_dir / "teaching" / "rules.md").write_text("# How to teach me (v9)\n- test\n", encoding="utf-8")
        sc_warn = subprocess.run([sys.executable, str(scripts / "score.py"), "--loop-dir", str(loop_dir)],
                                 capture_output=True, text=True, check=False)
        if "missing frozen snapshot teaching/versions/v9.md" not in sc_warn.stdout:
            fail(f"expected rules.md snapshot warning from score.py, got: {sc_warn.stdout}")

        # 6. Malformed judge CSV -> score.py must fail loudly
        (loop_dir / "loop1" / "episodes.csv").write_text(
            "conv,request,start_block,end_block,new_terms,repairs,resolved,understanding,retained,notes\n"
            f'{conv1.name},"Bad",1,4,1,0,accepted,9,,\n',
            encoding="utf-8",
        )
        bad = subprocess.run([sys.executable, str(scripts / "score.py"), "--loop-dir", str(loop_dir)],
                             capture_output=True, text=True, check=False)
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
