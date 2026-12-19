# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Plot Version A round-trip quality vs. input noise level -> results/noise-A.png.

Reads results/A.csv (built by consolidate.py). Clean runs are noise level 0.0 and
start both the char and the word line. Each point is the mean over the 4 texts.
Usage: uv run plot.py [--version A]
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent
SURFACE, TEXT, TEXT2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
SERIES = {"char": "#257de0", "word": "#f47230"}  # validated categorical slots 1-2
LEVELS = [0.0, 0.2, 0.4]
PANELS = [("score", "Judge score (1-5)", (0.8, 5.2)),
          ("cosine_sim", "Cosine similarity", (0, 1.05)),
          ("levenshtein_sim", "Levenshtein similarity", (0, 1.05))]


def load(version: str) -> list[dict]:
    with (ROOT / "results" / f"{version}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def mean_at(rows: list[dict], noise: str, level: float, key: str) -> float:
    pick = [r for r in rows if float(r["noise_level"]) == level
            and (r["noise_type"] == noise or (level == 0.0 and r["noise_type"] == "none"))]
    return sum(float(r[key]) for r in pick) / len(pick)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="A")
    args = ap.parse_args()
    rows = load(args.version)

    plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2,
                         "xtick.color": TEXT2, "ytick.color": TEXT2})
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), facecolor=SURFACE)
    for ax, (key, label, ylim) in zip(axes, PANELS):
        ax.set_facecolor(SURFACE)
        for noise, color in SERIES.items():
            ys = [mean_at(rows, noise, lv, key) for lv in LEVELS]
            ax.plot(LEVELS, ys, color=color, linewidth=2, marker="o", markersize=8,
                    markeredgecolor=SURFACE, markeredgewidth=2, label=f"{noise} noise", zorder=3)
            ax.annotate(f"{noise} {ys[-1]:.2f}", (LEVELS[-1], ys[-1]), xytext=(8, 0),
                        textcoords="offset points", va="center", color=TEXT, fontsize=9)
        ax.set_title(label, color=TEXT, fontsize=11, loc="left")
        ax.set_xticks(LEVELS, ["clean", "0.2", "0.4"])
        ax.set_xlim(-0.03, 0.52)
        ax.set_ylim(*ylim)
        ax.set_xlabel("noise level")
        ax.grid(axis="y", color=GRID, linewidth=1)
        ax.tick_params(length=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", ncol=2, frameon=False, labelcolor=TEXT)
    fig.suptitle(f"Version {args.version}: round-trip quality (EN->FR->HE->EN) vs. input noise, mean of 4 texts",
                 x=0.01, ha="left", color=TEXT, fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    out = ROOT / "results" / f"noise-{args.version}.png"
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    print(f"wrote {out.relative_to(ROOT)}")
    for noise in SERIES:
        print(noise, {k: [round(mean_at(rows, noise, lv, k), 3) for lv in LEVELS] for k, _, _ in PANELS})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
