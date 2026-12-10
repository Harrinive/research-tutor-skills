#!/usr/bin/env python3
"""score.py: turn the judge's episode scores into metrics, E, progress.csv and the chart.

Reads, for every loop folder loopN/:
  episodes.csv  one row per request, written by the judge (see teach-me-framework.md, "Metrics"):
                conv, request, mode (explain|polish), start_block, end_block,
                new_terms, repairs, resolved (accepted|partly|dropped),
                understanding (0-2, explain only), retained (1/0/blank), kept_ratio (0-1/blank)
  review.csv    independent reviewer: conv, overall (1-5)
  conversations/<conv>/transcript.md, and self_review.md for the loop
Computes from the transcript (not judged): ai_words, my_words, rounds for each request.
Pools ALL episodes from ALL loops for the z-scores, so every loop is re-measured on the same scale.
Writes loopN/episodes_scored.csv, teaching/progress.csv, and redraws teaching/progress.png.
"""
import csv
import re
import statistics as st
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ensure_root  # noqa: E402

ROOT = ensure_root()  # data folder: $TEACHING_LOOP_DIR or ~/.research-tutor/teaching-loop
RESOLVED = {"accepted": 1.0, "partly": 0.5, "dropped": 0.0}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def blocks(md):
    """transcript.md -> list of (speaker, text); block numbers start at 1."""
    parts = re.split(r"^## (Me|AI)\s*$", md.read_text(encoding="utf-8"), flags=re.M)
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def words(t):
    return len(re.findall(r"\S+", t))


def zs(xs):
    vals = [x for x in xs if x is not None]
    if len(vals) < 2:
        return [0.0 if x is not None else None for x in xs]
    m, s = st.mean(vals), st.pstdev(vals) or 1.0
    return [(x - m) / s if x is not None else None for x in xs]


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(st.mean(xs), 3) if xs else ""


def self_overall(d):
    f = d / "self_review.md"
    if not f.exists():
        return None
    m = re.search(r"Overall[^|\n]*\|\s*([\d.]+)", f.read_text(encoding="utf-8"))
    return num(m.group(1)) if m else None


eps = []
loops = sorted((p for p in ROOT.glob("loop*") if re.fullmatch(r"loop\d+", p.name)), key=lambda p: int(p.name[4:]))
reviews = {}
for L in loops:
    n = int(L.name[4:])
    if (L / "review.csv").exists():
        for r in csv.DictReader(open(L / "review.csv", encoding="utf-8")):
            reviews[(n, r["conv"])] = num(r.get("overall"))
    if not (L / "episodes.csv").exists():
        continue
    cache = {}
    for r in csv.DictReader(open(L / "episodes.csv", encoding="utf-8")):
        conv = r["conv"]
        if conv not in cache:
            t = L / "conversations" / conv / "transcript.md"
            cache[conv] = blocks(t) if t.exists() else []
        b = cache[conv]
        s, e = int(r["start_block"]), int(r["end_block"])
        seg = b[s - 1:e]
        ai = [t for who, t in seg if who == "AI"]
        me = [t for who, t in seg if who == "Me"]
        rounds = len(ai)
        if r["mode"] == "explain":
            parts = [num(r.get("understanding")) / 2 if num(r.get("understanding")) is not None else None,
                     num(r.get("retained"))]
        else:
            parts = [RESOLVED.get(r.get("resolved", "").strip()), num(r.get("kept_ratio"))]
        value = mean(parts)
        eps.append({**r, "loop": n, "ai_words": sum(map(words, ai)), "my_words": sum(map(words, me)),
                    "rounds": rounds, "new_terms_per_reply": (num(r.get("new_terms")) or 0) / rounds if rounds else None,
                    "value": value if value != "" else None})

if eps:
    zw, zr, zp = zs([e["ai_words"] for e in eps]), zs([e["rounds"] for e in eps]), zs([num(e["repairs"]) for e in eps])
    cost = [mean([a, b, c]) for a, b, c in zip(zw, zr, zp)]
    zc, zv = zs([c if c != "" else None for c in cost]), zs([e["value"] for e in eps])
    for e, v, c in zip(eps, zv, zc):
        e["E"] = round((v - c) / 2 ** 0.5, 3) if v is not None and c is not None else None

    for L in loops:
        n = int(L.name[4:])
        rows = [e for e in eps if e["loop"] == n]
        if rows:
            with open(L / "episodes_scored.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader(); w.writerows(rows)

cols = ["loop", "conversations", "requests", "E", "ai_words_per_resolved", "understanding", "retention",
        "rounds", "repairs_per_request", "new_terms_per_reply", "my_words_per_request", "kept_ratio",
        "ai_self_rating", "reviewer_rating"]
out = []
for L in loops:
    n = int(L.name[4:])
    rows = [e for e in eps if e["loop"] == n]
    if not rows:
        continue
    convs = sorted({e["conv"] for e in rows})
    resolved = [e for e in rows if RESOLVED.get(e.get("resolved", "").strip(), 0) > 0]
    explain = [e for e in rows if e["mode"] == "explain"]
    out.append({
        "loop": n, "conversations": len(convs), "requests": len(rows),
        "E": mean([e["E"] for e in rows]),
        "ai_words_per_resolved": round(sum(e["ai_words"] for e in rows) / len(resolved)) if resolved else "",
        "understanding": mean([num(e.get("understanding")) for e in explain]),
        "retention": mean([num(e.get("retained")) for e in explain]),
        "rounds": mean([e["rounds"] for e in rows]),
        "repairs_per_request": mean([num(e["repairs"]) for e in rows]),
        "new_terms_per_reply": mean([e["new_terms_per_reply"] for e in rows]),
        "my_words_per_request": mean([e["my_words"] for e in rows]),
        "kept_ratio": mean([num(e.get("kept_ratio")) for e in rows]),
        "ai_self_rating": self_overall(L) if self_overall(L) is not None else "",
        "reviewer_rating": mean([reviews.get((n, c)) for c in convs]),
    })
with open(ROOT / "teaching" / "progress.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
print(f"{len(eps)} episodes over {len(out)} loop(s) -> teaching/progress.csv")
subprocess.run([sys.executable, str(Path(__file__).parent / "plot_progress.py")], check=False)
