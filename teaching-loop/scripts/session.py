#!/usr/bin/env python3
"""session.py: record explain-only teaching-loop sessions without raw .jsonl or PDF bloat.

Usage:
  session.py start [--loop-dir PATH] [--topic "short label"] [--tool claude|gemini|zotero|other] [--conv-id ID] [--transcript PATH]
  session.py break [--loop-dir PATH] [--turns N] [--conv-id ID] [--transcript PATH]
  session.py status [--loop-dir PATH]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ensure_root, loop_root  # noqa: E402

CLAUDE_PROJECTS = Path(os.environ.get("CLAUDE_PROJECTS", str(Path.home() / ".claude" / "projects")))
DEFAULT = {"loop": 0, "loop_open": False, "topic": None, "active_convs": [], "learner_turns": 0}


def gemini_brains() -> list[Path]:
    env = os.environ.get("GEMINI_BRAIN")
    if env:
        return [Path(env).expanduser()]
    return [
        Path.home() / ".gemini" / "antigravity-cli" / "brain",
        Path.home() / ".gemini" / "antigravity" / "brain",
    ]


def now() -> str:
    return dt.datetime.now().isoformat(timespec="minutes")


def state_path(root: Path) -> Path:
    return root / "state.json"


def load(root: Path) -> dict:
    """Load state.json, transparently upgrading legacy single-conv / interactions keys."""
    s = dict(DEFAULT)
    s["active_convs"] = []
    sp = state_path(root)
    if sp.exists():
        old = json.loads(sp.read_text(encoding="utf-8"))
        for k in ("loop", "loop_open", "topic"):
            if k in old:
                s[k] = old[k]
        if "learner_turns" in old:
            s["learner_turns"] = old["learner_turns"]
        elif "interactions" in old:
            s["learner_turns"] = old["interactions"]
        if isinstance(old.get("active_convs"), list):
            s["active_convs"] = list(old["active_convs"])
        elif old.get("conv"):
            s["active_convs"] = [old["conv"]]
    return s


def save(root: Path, s: dict) -> None:
    state_path(root).write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")


def loop_dir(root: Path, s: dict) -> Path:
    return root / f"loop{s['loop']}"


def find_by_conv_id(tool: str, conv_id: str | None) -> Path | None:
    if not conv_id:
        return None
    if tool == "gemini":
        for brain in gemini_brains():
            for name in ("transcript_full.jsonl", "transcript.jsonl"):
                p = brain / conv_id / ".system_generated" / "logs" / name
                if p.is_file():
                    return p
    elif tool in ("claude", "zotero") and CLAUDE_PROJECTS.is_dir():
        matches = [p for p in CLAUDE_PROJECTS.rglob(f"{conv_id}.jsonl") if "subagents" not in p.parts]
        if matches:
            return max(matches, key=lambda f: f.stat().st_mtime)
    return None


def newest_claude_transcript(*, zotero: bool = False) -> Path | None:
    if not CLAUDE_PROJECTS.is_dir():
        return None
    files = []
    for p in CLAUDE_PROJECTS.rglob("*.jsonl"):
        if "subagents" in p.parts:
            continue
        is_zotero = "zotero" in str(p).lower()
        if zotero == is_zotero:
            files.append(p)
    if not files:
        return None
    p = max(files, key=lambda f: f.stat().st_mtime)
    return p if time.time() - p.stat().st_mtime < 600 else None


def newest_gemini_transcript() -> Path | None:
    files: list[Path] = []
    for brain in gemini_brains():
        if brain.is_dir():
            files.extend(brain.glob("*/.system_generated/logs/transcript_full.jsonl"))
    if not files:
        return None
    p = max(files, key=lambda f: f.stat().st_mtime)
    return p if time.time() - p.stat().st_mtime < 600 else None


def detect_transcript(tool: str, conv_id: str | None = None, explicit: str | None = None) -> Path | None:
    if explicit:
        p = Path(explicit).expanduser().resolve()
        return p if p.is_file() else None
    by_id = find_by_conv_id(tool, conv_id)
    if by_id:
        return by_id
    if tool == "claude":
        return newest_claude_transcript(zotero=False)
    if tool == "zotero":
        return newest_claude_transcript(zotero=True)
    if tool == "gemini":
        return newest_gemini_transcript()
    return None


def claude_user_text(e: dict) -> str | None:
    if e.get("type") != "user" or e.get("isMeta"):
        return None
    c = (e.get("message") or {}).get("content")
    if isinstance(c, list):
        c = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    if not isinstance(c, str) or not c.strip() or re.match(r"\s*<(local-command|command-|system-reminder)", c):
        return None
    return c.strip()


def claude_ai_text(e: dict) -> str | None:
    if e.get("type") != "assistant":
        return None
    c = (e.get("message") or {}).get("content")
    if isinstance(c, list):
        c = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return c.strip() if isinstance(c, str) and c.strip() else None


def convert(jsonl: Path, md: Path) -> int:
    """Convert Claude/Zotero or Gemini/Antigravity JSONL directly to clean alternating transcript.md.

    Fixes two known log artifacts:
    - Deduplicates consecutive identical user events (Antigravity duplicate USER_INPUT).
    - Merges consecutive same-speaker blocks (e.g., split PLANNER_RESPONSE tool narrations)
      so score.py counts true conversational rounds.
    """
    raw: list[tuple[str, str]] = []
    with open(jsonl, encoding="utf-8") as fh:
        for line in fh:
            try:
                e = json.loads(line)
            except Exception:
                continue
            etype = e.get("type")
            if etype == "USER_INPUT":  # Gemini / Antigravity
                matches = [
                    m.strip()
                    for m in re.findall(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", e.get("content") or "", re.S)
                    if m.strip()
                ]
                if matches:
                    raw.append(("Me", "\n\n".join(matches)))
            elif etype == "PLANNER_RESPONSE":  # Gemini / Antigravity
                c = (e.get("content") or "").strip()
                if c:
                    raw.append(("AI", c))
            else:
                u = claude_user_text(e)
                if u:
                    raw.append(("Me", u))
                else:
                    a = claude_ai_text(e)
                    if a:
                        raw.append(("AI", a))

    merged: list[tuple[str, str]] = []
    last_me: str | None = None
    for speaker, text in raw:
        if speaker == "Me":
            if text == last_me and merged and merged[-1][0] == "Me":
                continue  # skip consecutive duplicate USER_INPUT
            last_me = text
        if merged and merged[-1][0] == speaker:
            prev = merged[-1][1]
            if text != prev and text not in prev.split("\n\n"):
                merged[-1] = (speaker, prev + "\n\n" + text)
        else:
            merged.append((speaker, text))

    out = [f"## {speaker}\n\n{text}" for speaker, text in merged]
    md.write_text("\n\n".join(out) + ("\n" if out else ""), encoding="utf-8")
    return sum(1 for speaker, _ in merged if speaker == "Me")


def resolve_conv_dir(root: Path, rel_or_abs: str) -> Path:
    p = Path(rel_or_abs)
    return p if p.is_absolute() else (root / p)


def close_one_conv(
    root: Path,
    c: dict,
    turns: int | None = None,
    conv_id: str | None = None,
    transcript: str | None = None,
) -> int:
    d = resolve_conv_dir(root, c["dir"])
    n = turns
    tool = c.get("tool", "other")
    tp_path = detect_transcript(tool, conv_id or c.get("conv_id"), transcript or c.get("transcript"))
    if tp_path and tp_path.is_file():
        print(f"Transcript source: {tp_path}")
        counted = convert(tp_path, d / "transcript.md")
        n = counted if turns is None else turns
    elif not (d / "transcript.md").is_file():
        print(f"WARNING: no transcript found for {d.name}; pass --transcript <jsonl> / --conv-id <id>, or save transcript.md manually.")
    if n is None and (d / "transcript.md").is_file():
        n = len(re.findall(r"^## Me\s*$", (d / "transcript.md").read_text(encoding="utf-8"), flags=re.M))
    n = n or 0
    meta_path = d / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
    meta.update(ended=now(), learner_turns=n)
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"Saved conversation {d.name}: {n} learner turn(s).")
    return n


def matches_conv(c: dict, conv_id: str | None, tp: Path | None) -> bool:
    same_id = bool(conv_id and c.get("conv_id") == conv_id)
    same_tp = bool(tp and c.get("transcript") == str(tp))
    return same_id or same_tp


def cmd_start(a: argparse.Namespace) -> None:
    root = ensure_root(a.loop_dir)
    s = load(root)
    L = loop_dir(root, s)
    if not s["loop_open"]:
        (L / "conversations").mkdir(parents=True, exist_ok=True)
        (L / "loop.json").write_text(
            json.dumps({"loop": s["loop"], "topic": a.topic or "", "opened": now()}, indent=2) + "\n",
            encoding="utf-8",
        )
        s.update(loop_open=True, topic=a.topic or "", active_convs=[], learner_turns=0)
        print(f"Opened loop {s['loop']}" + (f" ({a.topic})" if a.topic else "") + ".")

    tp = detect_transcript(a.tool, a.conv_id, a.transcript)
    for existing in s["active_convs"]:
        if matches_conv(existing, a.conv_id, tp):
            print(f"Continuing conversation {Path(existing['dir']).name}.")
            save(root, s)
            return report(root, s)

    conv_root = L / "conversations"
    conv_root.mkdir(parents=True, exist_ok=True)
    k = len([p for p in conv_root.iterdir() if p.is_dir()]) + 1
    slug = "_" + re.sub(r"[^a-z0-9]+", "-", a.topic.lower()).strip("-") if a.topic else ""
    d = conv_root / f"{k:02d}_{a.tool}_{dt.date.today().isoformat()}{slug}"
    d.mkdir(parents=True)
    rel_dir = d.relative_to(root).as_posix()
    meta = {"loop": s["loop"], "tool": a.tool, "topic": a.topic or "", "started": now()}
    if a.conv_id:
        meta["conv_id"] = a.conv_id
    (d / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    s["active_convs"].append({
        "dir": rel_dir,
        "tool": a.tool,
        "conv_id": a.conv_id,
        "transcript": str(tp) if tp else None,
    })
    save(root, s)
    print(f"Recording conversation {d.name}.")
    report(root, s)


def cmd_break(a: argparse.Namespace) -> None:
    root = ensure_root(a.loop_dir)
    s = load(root)
    if not s["loop_open"]:
        print("No loop is open.")
        return report(root, s)

    active = s["active_convs"]
    tp_override = Path(a.transcript).expanduser().resolve() if a.transcript else None
    for idx, c in enumerate(active):
        is_target = matches_conv(c, a.conv_id, tp_override) or (len(active) == 1)
        s["learner_turns"] += close_one_conv(
            root,
            c,
            turns=a.turns if is_target else None,
            conv_id=a.conv_id if is_target else None,
            transcript=a.transcript if is_target else None,
        )
    s["active_convs"] = []

    L = loop_dir(root, s)
    meta = json.loads((L / "loop.json").read_text(encoding="utf-8"))
    meta.update(
        closed=now(),
        learner_turns=s["learner_turns"],
        conversations=len([p for p in (L / "conversations").iterdir() if p.is_dir()]),
    )
    (L / "loop.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"Closed loop {s['loop']}: {meta['conversations']} conversation(s), {s['learner_turns']} learner turn(s).")
    print(f"Loop folder: {L}")
    print("Next: run the blind judge and score.py (SKILL.md, step 3).")
    s.update(loop=s["loop"] + 1, loop_open=False, topic=None, active_convs=[], learner_turns=0)
    save(root, s)


def rules_version(root: Path) -> str:
    """Read active version tag (e.g. 'v1') from teaching/rules.md heading."""
    for name in ("rules.md", "current.md"):
        rules_path = root / "teaching" / name
        if rules_path.is_file():
            lines = rules_path.read_text(encoding="utf-8").splitlines()
            if lines:
                m = re.search(r"\b(v\d+)\b", lines[0])
                if m:
                    return m.group(1)
    return "v0"


def conv_count(root: Path, s: dict) -> int:
    conv_root = loop_dir(root, s) / "conversations"
    if not conv_root.is_dir():
        return 0
    return len([p for p in conv_root.iterdir() if p.is_dir()])


def status_line(root: Path, s: dict) -> str:
    ver = rules_version(root)
    if not s["loop_open"]:
        return f"Not calibrating (active teaching rules: {ver}). Run /teaching-loop to start a calibration sprint."
    total = conv_count(root, s)
    n_active = len(s["active_convs"])
    saved = max(total - n_active, 0)
    if n_active > 1:
        saved_note = f"{saved} saved; " if saved else ""
        if total >= 4:
            return (
                f"Calibrating teaching rules {ver}: {n_active} chats recording ({total} total, "
                f"{saved_note}target 2–4 reached — run /teaching-loop break to score & update)."
            )
        return (
            f"Calibrating teaching rules {ver}: {n_active} chats recording ({total} of ~2–4 total, "
            f"{saved_note}run /teaching-loop break when ready to score & update)."
        )
    if n_active == 1:
        if total >= 4:
            return (
                f"Calibrating teaching rules {ver}: recording chat #{total} "
                f"({saved} saved; target 2–4 reached — run /teaching-loop break to score & update)."
            )
        saved_note = f"{saved} saved; " if saved else ""
        return (
            f"Calibrating teaching rules {ver}: recording chat #{total} of ~2–4 "
            f"({saved_note}run /teaching-loop break when ready to score & update)."
        )
    return (
        f"Calibrating teaching rules {ver}: {total} chat(s) recorded (target 2–4; "
        "run /teaching-loop break when ready to score & update)."
    )


def report(root: Path, s: dict) -> None:
    print(f"Status: {status_line(root, s)}")
    print(f"Rules file: {root / 'teaching' / 'rules.md'}")


def cmd_status(a: argparse.Namespace) -> None:
    root = loop_root(a.loop_dir)
    report(root, load(root))


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start")
    st.add_argument("--loop-dir", help="Path to teaching-loop data directory")
    st.add_argument("--topic", help="Short 2-4 word topic label")
    st.add_argument("--tool", default="claude", choices=["claude", "gemini", "zotero", "other"])
    st.add_argument("--conv-id", help="Exact host conversation/session ID for deterministic binding")
    st.add_argument("--transcript", help="Explicit path to host JSONL transcript")
    br = sub.add_parser("break")
    br.add_argument("--loop-dir", help="Path to teaching-loop data directory")
    br.add_argument("--turns", type=int)
    br.add_argument("--conv-id", help="Exact host conversation/session ID")
    br.add_argument("--transcript", help="Explicit path to host JSONL transcript")
    qs = sub.add_parser("status")
    qs.add_argument("--loop-dir", help="Path to teaching-loop data directory")
    a = p.parse_args()
    {"start": cmd_start, "break": cmd_break, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    main()
