#!/usr/bin/env python3
"""comm.py: records the teaching loop (see ../SKILL.md).

  comm.py start --focus FILE [--tool claude|gemini|other] [--topic words]
        Opens a loop if none is open (copies the focus file, its .tex/.pdf twin and the learner's own
        notes file, what_i_know.tex/.md/.pdf next to it, into loopN/initial/), then starts recording this
        conversation in loopN/conversations/.
        If a loop is already open on the same file, adds this conversation to it (or continues the
        currently open conversation if the host transcript matches).
  comm.py break [--turns N] [--transcript JSONL]
        Closes the loop: saves the open conversation's transcript, copies the final files into
        loopN/final/. Then the AI runs the analysis (SKILL.md). For Gemini (Antigravity) the newest
        ~/.gemini/antigravity/brain/*/.system_generated/logs/transcript_full.jsonl is found and
        converted automatically; --transcript overrides it, --turns overrides the message count.
  comm.py status

Data folder (<LOOP>): $TEACHING_LOOP_DIR, or <skill-dir>/loop-data/ if it exists,
otherwise ~/.research-tutor/teaching-loop (see paths.py).
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ensure_root  # noqa: E402

ROOT = ensure_root()
STATE = ROOT / "state.json"
CLAUDE_PROJECTS = Path(os.environ.get("CLAUDE_PROJECTS", str(Path.home() / ".claude" / "projects")))
GEMINI_BRAIN = Path(os.environ.get("GEMINI_BRAIN", str(Path.home() / ".gemini" / "antigravity" / "brain")))
DEFAULT = {"loop": 0, "loop_open": False, "focus": None, "conv": None, "interactions": 0}


def now():
    return dt.datetime.now().isoformat(timespec="minutes")


def load():
    s = dict(DEFAULT)
    if STATE.exists():
        old = json.loads(STATE.read_text(encoding="utf-8"))
        s.update({k: v for k, v in old.items() if k in DEFAULT})
    return s


def save(s):
    STATE.write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")


def loop_dir(s):
    return ROOT / f"loop{s['loop']}"


def newest_transcript():
    """The Claude Code session being written right now = the newest .jsonl, touched in the last 10 minutes."""
    if not CLAUDE_PROJECTS.exists():
        return None
    files = [p for p in CLAUDE_PROJECTS.rglob("*.jsonl") if "subagents" not in p.parts]
    if not files:
        return None
    p = max(files, key=lambda f: f.stat().st_mtime)
    return p if time.time() - p.stat().st_mtime < 600 else None


def newest_gemini_transcript():
    """The Antigravity conversation being written right now (touched in the last 10 minutes)."""
    files = list(GEMINI_BRAIN.glob("*/.system_generated/logs/transcript_full.jsonl")) if GEMINI_BRAIN.exists() else []
    if not files:
        return None
    p = max(files, key=lambda f: f.stat().st_mtime)
    return p if time.time() - p.stat().st_mtime < 600 else None


def detect_transcript(tool):
    if tool == "claude":
        return newest_transcript()
    if tool == "gemini":
        return newest_gemini_transcript()
    return None


def snapshot(focus, dest):
    focus = Path(focus)
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    files = [focus, focus.with_suffix(".tex"), focus.with_suffix(".pdf"),
             focus.parent / "what_i_know.tex", focus.parent / "what_i_know.md", focus.parent / "what_i_know.pdf"]
    for f in files:
        if f.exists() and not (dest / f.name).exists():
            shutil.copy2(f, dest / f.name)


def my_text(e):
    if e.get("type") != "user" or e.get("isMeta"):
        return None
    c = (e.get("message") or {}).get("content")
    if isinstance(c, list):
        c = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    if not isinstance(c, str) or not c.strip() or re.match(r"\s*<(local-command|command-|system-reminder)", c):
        return None
    return c.strip()


def convert(jsonl, md):
    out, mine = [], 0
    with open(jsonl, encoding="utf-8") as fh:
        for line in fh:
            try:
                e = json.loads(line)
            except Exception:
                continue
            if e.get("type") == "USER_INPUT":  # Gemini / Antigravity log
                m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", e.get("content") or "", re.S)
                t = m.group(1).strip() if m else None
            elif e.get("type") == "PLANNER_RESPONSE":
                c = (e.get("content") or "").strip()
                if c:
                    out.append("## AI\n\n" + c)
                continue
            else:
                t = my_text(e)
            if t:
                mine += 1
                out.append("## Me\n\n" + t)
            elif e.get("type") == "assistant":
                c = (e.get("message") or {}).get("content")
                if isinstance(c, list):
                    c = "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
                if isinstance(c, str) and c.strip():
                    out.append("## AI\n\n" + c.strip())
    md.write_text("\n\n".join(out) + "\n", encoding="utf-8")
    return mine


def close_conv(s, turns=None, transcript=None):
    c = s["conv"]
    if not c:
        return
    d = Path(c["dir"])
    n = turns
    tp = transcript or c.get("transcript")
    if not tp and c.get("tool") == "gemini":
        found = newest_gemini_transcript()
        tp = str(found) if found else None
    if tp:
        print(f"Transcript source: {tp}")
    elif not (d / "transcript.md").exists():
        print("WARNING: no transcript found; pass --transcript <jsonl> or save transcript.md in the conversation folder.")
    if tp and Path(tp).exists():
        shutil.copy2(tp, d / "transcript.jsonl")
        counted = convert(d / "transcript.jsonl", d / "transcript.md")
        n = counted if turns is None else turns
    if n is None and (d / "transcript.md").exists():
        n = (d / "transcript.md").read_text(encoding="utf-8").count("## Me")
    n = n or 0
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    meta.update(ended=now(), my_messages=n)
    (d / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    s["interactions"] += n
    s["conv"] = None
    print(f"Saved conversation {d.name}: {n} of my messages.")


def cmd_start(a):
    s = load()
    focus = Path(a.focus).expanduser().resolve()
    if not focus.exists():
        raise SystemExit(f"Focus file not found: {focus}")
    if s["loop_open"] and Path(s["focus"]).with_suffix("") != focus.with_suffix(""):
        raise SystemExit(f"Loop {s['loop']} is open on {s['focus']}. Run `comm.py break` first, "
                         f"or start with that file to continue the loop.")
    L = loop_dir(s)
    if not s["loop_open"]:
        snapshot(focus, L / "initial")
        (L / "conversations").mkdir(parents=True, exist_ok=True)
        (L / "loop.json").write_text(json.dumps({"loop": s["loop"], "focus": str(focus), "opened": now()},
                                                indent=2) + "\n", encoding="utf-8")
        s.update(loop_open=True, focus=str(focus), interactions=0)
        print(f"Opened loop {s['loop']} on {focus.name}; initial copy saved.")
    tp = detect_transcript(a.tool)
    if s["conv"]:
        if tp and s["conv"].get("transcript") == str(tp):
            print(f"Continuing conversation {Path(s['conv']['dir']).name}.")
            save(s)
            return report(s)
        close_conv(s)
    root = L / "conversations"
    k = len([p for p in root.iterdir() if p.is_dir()]) + 1
    topic = "_" + re.sub(r"[^a-z0-9]+", "-", a.topic.lower()).strip("-") if a.topic else ""
    d = root / f"{k:02d}_{a.tool}_{dt.date.today().isoformat()}{topic}"
    d.mkdir(parents=True)
    meta = {"loop": s["loop"], "tool": a.tool, "started": now(), "transcript": str(tp) if tp else None}
    (d / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    s["conv"] = {"dir": str(d), "tool": a.tool, "transcript": meta["transcript"]}
    save(s)
    print(f"Recording conversation {d.name}.")
    report(s)


def cmd_break(a):
    s = load()
    if not s["loop_open"]:
        print("No loop is open.")
        return report(s)
    close_conv(s, a.turns, a.transcript)
    L = loop_dir(s)
    snapshot(s["focus"], L / "final")
    meta = json.loads((L / "loop.json").read_text(encoding="utf-8"))
    meta.update(closed=now(), my_messages=s["interactions"],
                conversations=len([p for p in (L / "conversations").iterdir() if p.is_dir()]))
    (L / "loop.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"Closed loop {s['loop']}: {meta['conversations']} conversation(s), {s['interactions']} of my messages.")
    print(f"Loop folder: {L}")
    print("Next: run the loop analysis (SKILL.md, step 3).")
    s.update(loop=s["loop"] + 1, loop_open=False, focus=None, interactions=0)
    save(s)


def report(s):
    state = f"open on {Path(s['focus']).name}" if s["loop_open"] else "not open"
    print(f"Loop {s['loop']} ({state}): {s['interactions']} of my messages saved so far.")
    print(f"How to teach me now: {ROOT / 'teaching' / 'current.md'}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start"); st.add_argument("--focus", required=True)
    st.add_argument("--tool", default="claude", choices=["claude", "gemini", "other"]); st.add_argument("--topic")
    br = sub.add_parser("break"); br.add_argument("--turns", type=int); br.add_argument("--transcript")
    sub.add_parser("status")
    a = p.parse_args()
    {"start": cmd_start, "break": cmd_break, "status": lambda a: report(load())}[a.cmd](a)
