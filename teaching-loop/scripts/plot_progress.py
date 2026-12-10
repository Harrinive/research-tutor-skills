"""Plot communication efficiency against loop number.

Reads  <LOOP>/teaching/progress.csv  (one row per loop; written by score.py)
Writes <LOOP>/teaching/progress.png
<LOOP> = $TEACHING_LOOP_DIR, or <skill-dir>/loop-data/ if it exists,
otherwise ~/.research-tutor/teaching-loop (see paths.py).

Written by score.py; see teach-me-framework.md, "Metrics". Empty cells are skipped.
"""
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

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else loop_root() / "teaching" / "progress.csv"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else loop_root() / "teaching" / "progress.png"

BLUE, ORANGE = "#257de0", "#f47230"          # categorical slots 1 and 2
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

# (column, title, which way is better)
PANELS = [
    ("E", "Communication efficiency E", "higher is better"),
    ("ai_words_per_resolved", "AI words per resolved request", "lower, if understanding holds"),
    ("understanding", "Understanding shown (0-2)", "higher is better"),
    ("retention", "Retention (not re-asked later)", "higher is better"),
    ("rounds", "Rounds per request", "lower is better"),
    ("repairs_per_request", "Repairs per request", "lower is better"),
    ("my_words_per_request", "Learner words per request", "lower is better"),
    (("ai_self_rating", "reviewer_rating"), "AI rating (1-5)", "gap = AI over- or under-confidence"),
]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


with open(SRC, newline="", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))
loops = [int(float(r["loop"])) for r in rows if num(r.get("loop")) is not None]


def series(col):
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
    for c, color, name in zip(cols, (BLUE, ORANGE), ("AI's own rating", "Independent reviewer")):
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

fig.suptitle(f"Communication efficiency across loops  ({len(loops)} so far; source: {SRC.name})",
             x=0.01, ha="left", fontsize=12, color=INK)
fig.tight_layout(h_pad=2.5, w_pad=2, rect=(0, 0, 1, 0.95))
fig.savefig(OUT, facecolor="white")
print(f"wrote {OUT}")
