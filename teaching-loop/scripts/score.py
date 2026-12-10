#!/usr/bin/env python3
"""score.py: validate judge CSVs, compute metrics and E, write progress.csv and the chart.

Reads, for every loop folder loopN/:
  episodes.csv  one row per request, written by the judge (see references/judge.md):
                conv, request, mode (explain|polish), start_block, end_block,
                new_terms, repairs, resolved (accepted|partly|dropped),
                understanding (0-2, explain only), retained (1/0/blank),
                kept_ratio (0-1/blank), notes (optional)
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

ROOT = ensure_root()
RESOLVED = {"accepted": 1.0, "partly": 0.5, "dropped": 0.0}
REQUIRED_EPISODE_COLS = (
    "conv", "request", "mode", "start_block", "end_block",
    "new_terms", "repairs", "resolved", "understanding", "retained", "kept_ratio",
)
REQUIRED_REVIEW_COLS = ("conv", "overall")
VALID_MODES = {"explain", "polish"}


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


def main():
    eps = []
    errors = []
    loops = sorted(
        (p for p in ROOT.glob("loop*") if re.fullmatch(r"loop\d+", p.name)),
        key=lambda p: int(p.name[4:]),
    )
    reviews = {}

    for L in loops:
        n = int(L.name[4:])
        conv_root = L / "conversations"
        valid_convs = sorted(p.name for p in conv_root.iterdir() if p.is_dir()) if conv_root.exists() else []

        review_path = L / "review.csv"
        if review_path.exists():
            with open(review_path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                fieldnames = reader.fieldnames or []
                missing = [c for c in REQUIRED_REVIEW_COLS if c not in fieldnames]
                if missing:
                    errors.append(f"{L.name}/review.csv: missing columns {missing}")
                else:
                    for idx, r in enumerate(reader, start=2):
                        if None in r:
                            errors.append(f"{L.name}/review.csv:{idx}: extra columns beyond header (unquoted comma?)")
                            continue
                        conv = (r.get("conv") or "").strip()
                        if conv not in valid_convs:
                            errors.append(
                                f"{L.name}/review.csv:{idx}: unknown conv {conv!r} (expected one of {valid_convs})"
                            )
                            continue
                        reviews[(n, conv)] = num(r.get("overall"))

        ep_path = L / "episodes.csv"
        if not ep_path.exists():
            continue

        cache = {}
        with open(ep_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []
            missing = [c for c in REQUIRED_EPISODE_COLS if c not in fieldnames]
            if missing:
                errors.append(f"{L.name}/episodes.csv: missing columns {missing}")
                continue
            for idx, r in enumerate(reader, start=2):
                if None in r:
                    errors.append(f"{L.name}/episodes.csv:{idx}: extra columns beyond header (unquoted comma?)")
                    continue
                conv = (r.get("conv") or "").strip()
                t = conv_root / conv / "transcript.md"
                if not conv or not t.exists():
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: transcript not found for conv {conv!r} "
                        f"(expected exact folder name from {valid_convs})"
                    )
                    continue
                if conv not in cache:
                    cache[conv] = blocks(t)
                b = cache[conv]

                mode = (r.get("mode") or "").strip().lower()
                if mode not in VALID_MODES:
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: invalid mode {r.get('mode')!r} (must be 'explain' or 'polish')"
                    )
                    continue

                resolved_raw = (r.get("resolved") or "").strip().lower()
                if resolved_raw and resolved_raw not in RESOLVED:
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: invalid resolved {r.get('resolved')!r} "
                        "(must be accepted, partly, or dropped)"
                    )
                    continue

                try:
                    s_blk, e_blk = int((r.get("start_block") or "").strip()), int((r.get("end_block") or "").strip())
                except ValueError:
                    errors.append(f"{L.name}/episodes.csv:{idx}: start_block/end_block must be integers")
                    continue
                if s_blk < 1 or e_blk < s_blk or (b and e_blk > len(b)):
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: block range {s_blk}..{e_blk} out of bounds "
                        f"for {conv} (1..{len(b)})"
                    )
                    continue

                seg = b[s_blk - 1:e_blk]
                ai = [txt for who, txt in seg if who == "AI"]
                me = [txt for who, txt in seg if who == "Me"]
                rounds = len(ai)
                if mode == "explain":
                    und = num(r.get("understanding"))
                    parts = [und / 2 if und is not None else None, num(r.get("retained"))]
                else:
                    parts = [RESOLVED.get(resolved_raw), num(r.get("kept_ratio"))]
                value = mean(parts)

                row = {c: (r.get(c) or "").strip() for c in REQUIRED_EPISODE_COLS}
                row["conv"] = conv
                row["mode"] = mode
                row["resolved"] = resolved_raw
                row["notes"] = (r.get("notes") or "").strip()
                row.update(
                    loop=n,
                    ai_words=sum(map(words, ai)),
                    my_words=sum(map(words, me)),
                    rounds=rounds,
                    new_terms_per_reply=(num(r.get("new_terms")) or 0) / rounds if rounds else None,
                    value=value if value != "" else None,
                )
                eps.append(row)

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        raise SystemExit(f"FAIL: {len(errors)} validation error(s) in judge CSV files; fix before scoring.")

    if eps:
        zw = zs([e["ai_words"] for e in eps])
        zr = zs([e["rounds"] for e in eps])
        zp = zs([num(e["repairs"]) for e in eps])
        cost = [mean([a, b, c]) for a, b, c in zip(zw, zr, zp)]
        zc = zs([c if c != "" else None for c in cost])
        zv = zs([e["value"] for e in eps])
        for e, v, c in zip(eps, zv, zc):
            e["E"] = round((v - c) / 2 ** 0.5, 3) if v is not None and c is not None else None

        scored_cols = list(REQUIRED_EPISODE_COLS) + [
            "notes", "loop", "ai_words", "my_words", "rounds", "new_terms_per_reply", "value", "E",
        ]
        for L in loops:
            n = int(L.name[4:])
            rows = [e for e in eps if e["loop"] == n]
            if rows:
                with open(L / "episodes_scored.csv", "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=scored_cols)
                    w.writeheader()
                    w.writerows(rows)

    cols = [
        "loop", "conversations", "requests", "E", "ai_words_per_resolved", "understanding", "retention",
        "rounds", "repairs_per_request", "new_terms_per_reply", "my_words_per_request", "kept_ratio",
        "ai_self_rating", "reviewer_rating",
    ]
    out = []
    for L in loops:
        n = int(L.name[4:])
        rows = [e for e in eps if e["loop"] == n]
        if not rows:
            continue
        convs = sorted({e["conv"] for e in rows})
        resolved = [e for e in rows if RESOLVED.get(e["resolved"], 0) > 0]
        explain = [e for e in rows if e["mode"] == "explain"]
        self_rating = self_overall(L)
        out.append({
            "loop": n, "conversations": len(convs), "requests": len(rows),
            "E": mean([e["E"] for e in rows]),
            "ai_words_per_resolved": round(sum(e["ai_words"] for e in rows) / len(resolved)) if resolved else "",
            "understanding": mean([num(e["understanding"]) for e in explain]),
            "retention": mean([num(e["retained"]) for e in explain]),
            "rounds": mean([e["rounds"] for e in rows]),
            "repairs_per_request": mean([num(e["repairs"]) for e in rows]),
            "new_terms_per_reply": mean([e["new_terms_per_reply"] for e in rows]),
            "my_words_per_request": mean([e["my_words"] for e in rows]),
            "kept_ratio": mean([num(e["kept_ratio"]) for e in rows]),
            "ai_self_rating": self_rating if self_rating is not None else "",
            "reviewer_rating": mean([reviews.get((n, c)) for c in convs]),
        })
    with open(ROOT / "teaching" / "progress.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    print(f"{len(eps)} episodes over {len(out)} loop(s) -> teaching/progress.csv")
    subprocess.run([sys.executable, str(Path(__file__).parent / "plot_progress.py")], check=False)


if __name__ == "__main__":
    main()
