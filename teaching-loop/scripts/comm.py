#!/usr/bin/env python3
"""comm.py: record explain-only teaching-loop sessions without raw .jsonl or PDF bloat.

Usage:
  comm.py start [--topic "short label"] [--tool claude|gemini|zotero|other] [--conv-id ID] [--transcript PATH]
  comm.py break [--turns N] [--conv-id ID] [--transcript PATH]
  comm.py status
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
from paths import ensure_root  # noqa: E402

ROOT = ensure_root()
STATE = ROOT / "state.json"
CLAUDE_PROJECTS = Path(os.environ.get("CLAUDE_PROJECTS", str(Path.home() / ".claude" / "projects")))
GEMINI_BRAIN = Path(os.environ.get("GEMINI_BRAIN", str(Path.home() / ".gemini" / "antigravity" / "brain")))
DEFAULT = {"loop": 0, "loop_open": False, "topic": None, "conv": None, "interactions": 0}


def now() -> str:
    return dt.datetime.now().isoformat(timespec="minutes")


def load() -> dict:
    s = dict(DEFAULT)
    if STATE.exists():
        old = json.loads(STATE.read_text(encoding="utf-8"))
        s.update({k: v for k, v in old.items() if k in DEFAULT})
    return s


def save(s: dict) -> None:
    STATE.write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")


def loop_dir(s: dict) -> Path:
    return ROOT / f"loop{s['loop']}"


def find_by_conv_id(tool: str, conv_id: str | None) -> Path | None:
    if not conv_id:
        return None
    if tool == "gemini":
        for name in ("transcript_full.jsonl", "transcript.jsonl"):
            p = GEMINI_BRAIN / conv_id / ".system_generated" / "logs" / name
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
    if not GEMINI_BRAIN.is_dir():
        return None
    files = list(GEMINI_BRAIN.glob("*/.system_generated/logs/transcript_full.jsonl"))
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


def resolve_conv_dir(rel_or_abs: str) -> Path:
    p = Path(rel_or_abs)
    return p if p.is_absolute() else (ROOT / p)


def close_conv(s: dict, turns: int | None = None, conv_id: str | None = None, transcript: str | None = None) -> None:
    c = s["conv"]
    if not c:
        return
    d = resolve_conv_dir(c["dir"])
    n = turns
    tool = c.get("tool", "other")
    tp_path = detect_transcript(tool, conv_id or c.get("conv_id"), transcript or c.get("transcript"))
    if tp_path and tp_path.is_file():
        print(f"Transcript source: {tp_path}")
        counted = convert(tp_path, d / "transcript.md")
        n = counted if turns is None else turns
    elif not (d / "transcript.md").is_file():
        print("WARNING: no transcript found; pass --transcript <jsonl> / --conv-id <id>, or save transcript.md manually.")
    if n is None and (d / "transcript.md").is_file():
        n = len(re.findall(r"^## Me\s*$", (d / "transcript.md").read_text(encoding="utf-8"), flags=re.M))
    n = n or 0
    meta_path = d / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
    meta.update(ended=now(), my_messages=n)
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    s["interactions"] += n
    s["conv"] = None
    print(f"Saved conversation {d.name}: {n} learner turn(s).")


def cmd_start(a: argparse.Namespace) -> None:
    s = load()
    L = loop_dir(s)
    if not s["loop_open"]:
        (L / "conversations").mkdir(parents=True, exist_ok=True)
        (L / "loop.json").write_text(
            json.dumps({"loop": s["loop"], "topic": a.topic or "", "opened": now()}, indent=2) + "\n",
            encoding="utf-8",
        )
        s.update(loop_open=True, topic=a.topic or "", interactions=0)
        print(f"Opened loop {s['loop']}" + (f" ({a.topic})" if a.topic else "") + ".")
    tp = detect_transcript(a.tool, a.conv_id, a.transcript)
    if s["conv"]:
        same_id = a.conv_id and s["conv"].get("conv_id") == a.conv_id
        same_tp = tp and s["conv"].get("transcript") == str(tp)
        if same_id or same_tp:
            print(f"Continuing conversation {Path(s['conv']['dir']).name}.")
            save(s)
            return report(s)
        close_conv(s)
    root = L / "conversations"
    root.mkdir(parents=True, exist_ok=True)
    k = len([p for p in root.iterdir() if p.is_dir()]) + 1
    slug = "_" + re.sub(r"[^a-z0-9]+", "-", a.topic.lower()).strip("-") if a.topic else ""
    d = root / f"{k:02d}_{a.tool}_{dt.date.today().isoformat()}{slug}"
    d.mkdir(parents=True)
    rel_dir = d.relative_to(ROOT).as_posix()
    meta = {"loop": s["loop"], "tool": a.tool, "topic": a.topic or "", "started": now()}
    if a.conv_id:
        meta["conv_id"] = a.conv_id
    (d / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    s["conv"] = {
        "dir": rel_dir,
        "tool": a.tool,
        "conv_id": a.conv_id,
        "transcript": str(tp) if tp else None,
    }
    save(s)
    print(f"Recording conversation {d.name}.")
    report(s)


def cmd_break(a: argparse.Namespace) -> None:
    s = load()
    if not s["loop_open"]:
        print("No loop is open.")
        return report(s)
    close_conv(s, a.turns, a.conv_id, a.transcript)
    L = loop_dir(s)
    meta = json.loads((L / "loop.json").read_text(encoding="utf-8"))
    meta.update(
        closed=now(),
        my_messages=s["interactions"],
        conversations=len([p for p in (L / "conversations").iterdir() if p.is_dir()]),
    )
    (L / "loop.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"Closed loop {s['loop']}: {meta['conversations']} conversation(s), {s['interactions']} learner turn(s).")
    print(f"Loop folder: {L}")
    print("Next: run the blind judge and score.py (SKILL.md, step 3).")
    s.update(loop=s["loop"] + 1, loop_open=False, topic=None, interactions=0)
    save(s)


def report(s: dict) -> None:
    topic = f" ({s['topic']})" if s.get("topic") else ""
    state = f"open{topic}" if s["loop_open"] else "not open"
    print(f"Loop {s['loop']} ({state}): {s['interactions']} learner turn(s) saved so far.")
    print(f"How to teach me now: {ROOT / 'teaching' / 'current.md'}")


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start")
    st.add_argument("--topic", help="Short 2-4 word topic label")
    st.add_argument("--tool", default="claude", choices=["claude", "gemini", "zotero", "other"])
    st.add_argument("--conv-id", help="Exact host conversation/session ID for deterministic binding")
    st.add_argument("--transcript", help="Explicit path to host JSONL transcript")
    br = sub.add_parser("break")
    br.add_argument("--turns", type=int)
    br.add_argument("--conv-id", help="Exact host conversation/session ID")
    br.add_argument("--transcript", help="Explicit path to host JSONL transcript")
    sub.add_parser("status")
    a = p.parse_args()
    {"start": cmd_start, "break": cmd_break, "status": lambda _: report(load())}[a.cmd](a)


if __name__ == "__main__":
    main()
