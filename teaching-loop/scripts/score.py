#!/usr/bin/env python3
"""score.py: validate judge CSVs, compute baseline-anchored E and raw metrics, check rules.md, plot progress.

Reads, for every loopN/:
  episodes.csv  conv, request, start_block, end_block, new_terms, repairs,
                resolved (accepted|partly|dropped), understanding (0|1|2),
                retained (1|0|blank), notes (optional)
  judge.csv     conv, overall (1-5)  (falls back to legacy review.csv if absent)
  conversations/<conv>/transcript.md, and optional per-conv or loop-level self_review.md

Anchors z-scores to the earliest baseline loops (holding >= 5 episodes, or all
episodes when total < 5) using frozen (mu, sd) so closing later loops never
rewrites earlier E values.
"""
from __future__ import annotations

import argparse
import csv
import re
import statistics as st
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ensure_root  # noqa: E402

RESOLVED = {"accepted": 1.0, "partly": 0.5, "dropped": 0.0}
REQUIRED_EPISODE_COLS = (
    "conv", "request", "start_block", "end_block",
    "new_terms", "repairs", "resolved", "understanding", "retained",
)
REQUIRED_JUDGE_COLS = ("conv", "overall")
MIN_BASELINE_EPISODES = 5
MAX_RULES_LINES = 50


def num(x) -> float | None:
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def blocks(md: Path) -> list[tuple[str, str]]:
    """transcript.md -> list of (speaker, text); block numbers start at 1."""
    parts = re.split(r"^## (Me|AI)\s*$", md.read_text(encoding="utf-8"), flags=re.M)
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def words(t: str) -> int:
    return len(re.findall(r"\S+", t))


def mean_opt(xs) -> float | None:
    vals = [x for x in xs if x is not None]
    return round(st.mean(vals), 3) if vals else None


def fmt_mean(xs) -> str | float:
    m = mean_opt(xs)
    return "" if m is None else m


def baseline_mask(eps: list[dict]) -> tuple[list[bool], list[int]]:
    """Select earliest loops until cumulative episode count >= MIN_BASELINE_EPISODES."""
    loop_ids = sorted({e["loop"] for e in eps})
    chosen: list[int] = []
    count = 0
    for lid in loop_ids:
        chosen.append(lid)
        count += sum(1 for e in eps if e["loop"] == lid)
        if count >= MIN_BASELINE_EPISODES:
            break
    chosen_set = set(chosen)
    return [e["loop"] in chosen_set for e in eps], chosen


def anchored_z(xs: list[float | None], is_base: list[bool]) -> list[float | None]:
    """Z-score using frozen baseline mean and std (fallback: 1.0, never shifting pooled std)."""
    base_vals = [x for x, b in zip(xs, is_base) if b and x is not None]
    if not base_vals:
        return [0.0 if x is not None else None for x in xs]
    mu = st.mean(base_vals)
    sd = (st.pstdev(base_vals) if len(base_vals) >= 2 else 0.0) or 1.0
    return [(x - mu) / sd if x is not None else None for x in xs]


def extract_overall_ratings(md_path: Path) -> list[float]:
    if not md_path.is_file():
        return []
    text = md_path.read_text(encoding="utf-8")
    vals: list[float] = []
    for m in re.finditer(r"Overall[^|\n]*\|\s*([\d.]+)", text):
        v = num(m.group(1))
        if v is not None:
            vals.append(v)
    return vals


def self_overall(L: Path, convs: list[str]) -> float | None:
    """Average per-conversation self_review.md ratings when present, else loop-level self_review.md."""
    per_conv: list[float] = []
    for c in convs:
        vals = extract_overall_ratings(L / "conversations" / c / "self_review.md")
        if vals:
            per_conv.append(st.mean(vals))
    if per_conv:
        return round(st.mean(per_conv), 3)
    vals = extract_overall_ratings(L / "self_review.md")
    return round(st.mean(vals), 3) if vals else None


def check_rules_health(root: Path) -> list[str]:
    """Mechanical checks on teaching/rules.md cap, version snapshot, and changelog sync."""
    warnings: list[str] = []
    teaching = root / "teaching"
    rules_path = teaching / "rules.md"
    if not rules_path.is_file():
        return ["teaching/rules.md is missing"]
    lines = rules_path.read_text(encoding="utf-8").splitlines()
    if len(lines) > MAX_RULES_LINES:
        warnings.append(f"teaching/rules.md has {len(lines)} lines (keep <= {MAX_RULES_LINES} lines / 1 page)")
    if lines:
        m = re.search(r"\b(v\d+)\b", lines[0])
        if m:
            ver = m.group(1)
            snap = teaching / "versions" / f"{ver}.md"
            if not snap.is_file():
                warnings.append(f"missing frozen snapshot teaching/versions/{ver}.md for {ver}")
            cl_path = teaching / "changelog.md"
            if cl_path.is_file():
                cl_text = cl_path.read_text(encoding="utf-8")
                if not re.search(rf"^\|\s*{re.escape(ver)}\s*\|", cl_text, flags=re.M):
                    warnings.append(f"teaching/changelog.md has no row for {ver}")
    return warnings


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate judge CSVs, compute anchored E, and plot progress.")
    parser.add_argument("--loop-dir", help="Path to teaching-loop data directory")
    args = parser.parse_args()

    root = ensure_root(args.loop_dir)
    eps: list[dict] = []
    errors: list[str] = []
    loops = sorted(
        (p for p in root.glob("loop*") if re.fullmatch(r"loop\d+", p.name)),
        key=lambda p: int(p.name[4:]),
    )
    judge_ratings: dict[tuple[int, str], float | None] = {}

    for L in loops:
        n = int(L.name[4:])
        conv_root = L / "conversations"
        valid_convs = sorted(p.name for p in conv_root.iterdir() if p.is_dir()) if conv_root.is_dir() else []

        judge_path = L / "judge.csv"
        if not judge_path.is_file() and (L / "review.csv").is_file():
            judge_path = L / "review.csv"  # legacy fallback
        if judge_path.is_file():
            jname = judge_path.name
            with open(judge_path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                fieldnames = reader.fieldnames or []
                missing = [c for c in REQUIRED_JUDGE_COLS if c not in fieldnames]
                if missing:
                    errors.append(f"{L.name}/{jname}: missing columns {missing}")
                else:
                    for idx, r in enumerate(reader, start=2):
                        if None in r:
                            errors.append(f"{L.name}/{jname}:{idx}: extra columns (unquoted comma?)")
                            continue
                        conv = (r.get("conv") or "").strip()
                        if conv not in valid_convs:
                            errors.append(
                                f"{L.name}/{jname}:{idx}: unknown conv {conv!r} (expected one of {valid_convs})"
                            )
                            continue
                        ov = num(r.get("overall"))
                        if ov is None or not (1.0 <= ov <= 5.0):
                            errors.append(f"{L.name}/{jname}:{idx}: overall must be 1..5, got {r.get('overall')!r}")
                            continue
                        judge_ratings[(n, conv)] = ov

        ep_path = L / "episodes.csv"
        if not ep_path.is_file():
            continue

        cache: dict[str, list[tuple[str, str]]] = {}
        with open(ep_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []
            missing = [c for c in REQUIRED_EPISODE_COLS if c not in fieldnames]
            if missing:
                errors.append(f"{L.name}/episodes.csv: missing columns {missing}")
                continue
            for idx, r in enumerate(reader, start=2):
                if None in r:
                    errors.append(f"{L.name}/episodes.csv:{idx}: extra columns (unquoted comma?)")
                    continue
                conv = (r.get("conv") or "").strip()
                t = conv_root / conv / "transcript.md"
                if not conv or not t.is_file():
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: transcript not found for conv {conv!r} "
                        f"(expected one of {valid_convs})"
                    )
                    continue
                if conv not in cache:
                    cache[conv] = blocks(t)
                b = cache[conv]

                resolved_raw = (r.get("resolved") or "").strip().lower()
                if resolved_raw not in RESOLVED:
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: invalid resolved {r.get('resolved')!r} "
                        "(must be accepted, partly, or dropped)"
                    )
                    continue

                und_raw = (r.get("understanding") or "").strip()
                if und_raw not in ("0", "1", "2"):
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: understanding must be 0, 1, or 2 (got {und_raw!r})"
                    )
                    continue
                und = float(und_raw)

                ret_raw = (r.get("retained") or "").strip()
                if ret_raw not in ("", "0", "1"):
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: retained must be 0, 1, or blank (got {ret_raw!r})"
                    )
                    continue
                ret = float(ret_raw) if ret_raw else None

                try:
                    s_blk = int((r.get("start_block") or "").strip())
                    e_blk = int((r.get("end_block") or "").strip())
                    nt = int((r.get("new_terms") or "").strip())
                    rep = int((r.get("repairs") or "").strip())
                except ValueError:
                    errors.append(f"{L.name}/episodes.csv:{idx}: block numbers, new_terms, and repairs must be integers")
                    continue
                if nt < 0 or rep < 0:
                    errors.append(f"{L.name}/episodes.csv:{idx}: new_terms and repairs must be >= 0")
                    continue
                if s_blk < 1 or e_blk < s_blk or (b and e_blk > len(b)):
                    errors.append(
                        f"{L.name}/episodes.csv:{idx}: block range {s_blk}..{e_blk} out of bounds "
                        f"for {conv} (1..{len(b)})"
                    )
                    continue

                seg = b[s_blk - 1 : e_blk]
                ai = [txt for who, txt in seg if who == "AI"]
                me = [txt for who, txt in seg if who == "Me"]
                rounds = len(ai)
                value = mean_opt([und / 2.0, ret])

                row = {c: (r.get(c) or "").strip() for c in REQUIRED_EPISODE_COLS}
                row["conv"] = conv
                row["resolved"] = resolved_raw
                row["notes"] = (r.get("notes") or "").strip()
                row.update(
                    loop=n,
                    ai_words=sum(map(words, ai)),
                    my_words=sum(map(words, me)),
                    rounds=rounds,
                    new_terms_per_reply=round(nt / rounds, 3) if rounds else None,
                    value=value,
                )
                eps.append(row)

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        raise SystemExit(f"FAIL: {len(errors)} validation error(s) in judge CSV files; fix before scoring.")

    base_loops: list[int] = []
    if eps:
        is_base, base_loops = baseline_mask(eps)
        zw = anchored_z([float(e["ai_words"]) for e in eps], is_base)
        zr = anchored_z([float(e["rounds"]) for e in eps], is_base)
        zp = anchored_z([num(e["repairs"]) for e in eps], is_base)
        zt = anchored_z([e["new_terms_per_reply"] for e in eps], is_base)
        cost = [mean_opt([a, b, c, d]) for a, b, c, d in zip(zw, zr, zp, zt)]
        zc = anchored_z(cost, is_base)
        zv = anchored_z([e["value"] for e in eps], is_base)
        for e, v, c in zip(eps, zv, zc):
            e["E"] = round((v - c) / (2.0 ** 0.5), 3) if v is not None and c is not None else None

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
        "loop", "conversations", "episodes", "E", "ai_words_per_resolved", "understanding", "retention",
        "rounds", "repairs_per_episode", "new_terms_per_reply", "my_words_per_episode",
        "self_rating", "judge_rating",
    ]
    out = []
    for L in loops:
        n = int(L.name[4:])
        rows = [e for e in eps if e["loop"] == n]
        if not rows:
            continue
        convs = sorted({e["conv"] for e in rows})
        resolved = [e for e in rows if RESOLVED.get(e["resolved"], 0.0) > 0]
        self_rating = self_overall(L, convs)
        out.append({
            "loop": n,
            "conversations": len(convs),
            "episodes": len(rows),
            "E": fmt_mean([e["E"] for e in rows]),
            "ai_words_per_resolved": round(sum(e["ai_words"] for e in rows) / len(resolved)) if resolved else "",
            "understanding": fmt_mean([num(e["understanding"]) for e in rows]),
            "retention": fmt_mean([num(e["retained"]) for e in rows]),
            "rounds": fmt_mean([e["rounds"] for e in rows]),
            "repairs_per_episode": fmt_mean([num(e["repairs"]) for e in rows]),
            "new_terms_per_reply": fmt_mean([e["new_terms_per_reply"] for e in rows]),
            "my_words_per_episode": fmt_mean([e["my_words"] for e in rows]),
            "self_rating": self_rating if self_rating is not None else "",
            "judge_rating": fmt_mean([judge_ratings.get((n, c)) for c in convs]),
        })

    progress_path = root / "teaching" / "progress.csv"
    with open(progress_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    anchor_msg = f" (baseline anchored to loop {base_loops})" if base_loops else ""
    print(f"{len(eps)} episodes over {len(out)} loop(s){anchor_msg} -> {progress_path}")

    for warn in check_rules_health(root):
        print(f"WARN: {warn}")

    plot_path = root / "teaching" / "progress.png"
    subprocess.run(
        [sys.executable, str(Path(__file__).parent / "plot_progress.py"), str(progress_path), str(plot_path)],
        check=False,
    )


if __name__ == "__main__":
    main()
