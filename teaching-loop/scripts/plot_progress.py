"""Plot communication efficiency and raw teaching metrics across loops.

Reads  <LOOP>/teaching/progress.csv (written by score.py)
Writes <LOOP>/teaching/progress.png
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    print("skipping chart: matplotlib is not installed (progress.csv was still written)")
    raise SystemExit(0)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paths import loop_root  # noqa: E402

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

# (column, title, direction cue)
PANELS = [
    ("E", "Communication efficiency E", "higher is better (vs baseline)"),
    ("ai_words_per_resolved", "AI words per resolved episode", "lower, if understanding holds"),
    ("understanding", "Understanding shown (0-2)", "higher is better"),
    ("retention", "Retention across sessions", "higher is better"),
    ("rounds", "Rounds per episode", "lower is better"),
    ("repairs_per_episode", "Repairs per episode", "lower is better"),
    ("new_terms_per_reply", "New terms per reply", "lower (cognitive-load cap)"),
    (("self_rating", "judge_rating"), "Tutor rating (1-5)", "gap = over-/under-confidence"),
]


def num(x) -> float | None:
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot teaching-loop progress panels.")
    parser.add_argument("src", nargs="?", help="Path to progress.csv")
    parser.add_argument("out", nargs="?", help="Path to output progress.png")
    parser.add_argument("--loop-dir", help="Path to teaching-loop data directory")
    args = parser.parse_args()

    root = loop_root(args.loop_dir)
    src = Path(args.src) if args.src else root / "teaching" / "progress.csv"
    out = Path(args.out) if args.out else root / "teaching" / "progress.png"

    with open(src, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    loops = [int(float(r["loop"])) for r in rows if num(r.get("loop")) is not None]

    def series(col: str):
        pts = [(int(float(r["loop"])), num(r.get(col))) for r in rows if num(r.get("loop")) is not None]
        return [(x, y) for x, y in pts if y is not None]

    def draw(ax, pts, color, label=None):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=color, linewidth=2, marker="o", markersize=7,
                markeredgecolor="white", markeredgewidth=2, label=label, zorder=3)
        ax.annotate(f"{ys[-1]:,.0f}" if abs(ys[-1]) >= 100 else f"{ys[-1]:.2g}", (xs[-1], ys[-1]),
                    textcoords="offset points", xytext=(7, 0), va="center", fontsize=9, color=INK)

    fig, axes = plt.subplots(2, 4, figsize=(13, 6), dpi=150)
    for ax, (col, title, better) in zip(axes.flat, PANELS):
        ax.set_title(title, loc="left", fontsize=11, color=INK, pad=16)
        ax.text(0, 1.02, better, transform=ax.transAxes, fontsize=8.5, color=MUTED)
        cols = col if isinstance(col, tuple) else (col,)
        drawn = False
        for c, color, name in zip(cols, (BLUE, ORANGE), ("Tutor self-rating", "Blind judge")):
            pts = series(c)
            if pts:
                draw(ax, pts, color, name if len(cols) > 1 else None)
                drawn = True
        if not drawn:
            ax.text(0.5, 0.5, "no data yet", transform=ax.transAxes, ha="center", va="center",
                    fontsize=9, color=MUTED)
        if len(cols) > 1 and drawn:
            ax.legend(frameon=False, fontsize=8, loc="best")
        ax.set_xticks(loops or [0])
        ax.set_xlabel("Loop", fontsize=9, color=MUTED)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(GRID)
        ax.tick_params(colors=MUTED, labelsize=8.5, length=0)

    fig.suptitle(f"Teaching efficiency across loops  ({len(loops)} so far; source: {src.name})",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout(h_pad=2.5, w_pad=2, rect=(0, 0, 1, 0.95))
    fig.savefig(out, facecolor="white")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
