# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Agreement between the LLM judge and human raters -> results/confusion.md, results/confusion.png.

Runs ONLY if a human ratings file exists (default results/human.csv); otherwise it prints the
required columns and writes nothing. It never invents human ratings.

human.csv columns (one row per rated run; header required, UTF-8):
  version                  A | B                                      (required)
  condition                clean | char02 | char04 | word02 | word04  (required)
  text_id                  t1 | t2 | t3 | t4                          (required)
  human_meaning_preserved  true | false                               (required)
  human_score              1-5 integer                                (optional)
  rater                    rater id / initials                        (optional)
Rows are joined to results/A.csv and results/B.csv on (version, condition, text_id).
Usage: uv run confusion.py [--human results/human.csv] [--out-dir results]
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIRED = ["version", "condition", "text_id", "human_meaning_preserved"]
OPTIONAL = ["human_score", "rater"]
TRUE, FALSE = {"true", "1", "yes", "y"}, {"false", "0", "no", "n"}


def to_bool(v: str, where: str) -> bool:
    s = v.strip().lower()
    if s in TRUE:
        return True
    if s in FALSE:
        return False
    raise SystemExit(f"{where}: cannot read {v!r} as true/false")


def load_judge() -> dict[tuple[str, str, str], dict]:
    rows = {}
    for v in ("A", "B"):
        with (ROOT / "results" / f"{v}.csv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                rows[(r["version"], r["condition"], r["text_id"])] = r
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--human", type=Path, default=ROOT / "results" / "human.csv")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "results")
    args = ap.parse_args()
    if not args.human.exists():
        print(f"{args.human} not found: skipping confusion.md / confusion.png (no human ratings to compare).")
        print("Create it with columns: " + ", ".join(REQUIRED) + "  (optional: " + ", ".join(OPTIONAL) + ")")
        return 0

    judge = load_judge()
    with args.human.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"{args.human} is missing columns: {missing}")
        human = list(reader)

    pairs, scores = [], []
    for i, h in enumerate(human, start=2):
        key = (h["version"].strip(), h["condition"].strip(), h["text_id"].strip())
        if key not in judge:
            raise SystemExit(f"{args.human}:{i}: no judged run for {key}")
        j = judge[key]
        pairs.append((to_bool(h["human_meaning_preserved"], f"{args.human}:{i}"), j["meaning_preserved"] == "true"))
        if h.get("human_score", "").strip():
            scores.append((int(h["human_score"]), int(j["score"])))

    tp = sum(h and j for h, j in pairs)
    tn = sum(not h and not j for h, j in pairs)
    fp = sum(not h and j for h, j in pairs)   # judge says preserved, human says not
    fn = sum(h and not j for h, j in pairs)   # judge says broken, human says preserved
    n = len(pairs)
    acc = (tp + tn) / n
    po, pe = acc, ((tp + fp) * (tp + fn) + (tn + fn) * (tn + fp)) / (n * n)
    kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")

    md = ["# Judge vs human: meaning_preserved", "", f"Rows: {n} (from {args.human.name})", "",
          "| | judge: preserved | judge: not preserved |", "|---|---|---|",
          f"| **human: preserved** | {tp} (TP) | {fn} (FN) |",
          f"| **human: not preserved** | {fp} (FP) | {tn} (TN) |", "",
          f"- accuracy {acc:.3f}, Cohen's kappa {kappa:.3f}",
          f"- precision (judge 'preserved' is right) {prec:.3f}, recall {rec:.3f}",
          f"- FP = judge passed a translation the human rejected: {fp}", ""]
    if scores:
        md += ["## Score (1-5): rows = human, columns = judge", "",
               "| human \\ judge | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for hs in range(1, 6):
            md.append(f"| {hs} | " + " | ".join(str(sum(1 for a, b in scores if a == hs and b == js))
                                              for js in range(1, 6)) + " |")
        exact = sum(a == b for a, b in scores) / len(scores)
        within1 = sum(abs(a - b) <= 1 for a, b in scores) / len(scores)
        md += ["", f"- exact agreement {exact:.3f}, within +/-1: {within1:.3f} (n = {len(scores)})", ""]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "confusion.md").write_text("\n".join(md), encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cce3fd", "#519ced", "#1757ac"])
    grid = [[tp, fn], [fp, tn]]
    fig, ax = plt.subplots(figsize=(5, 4.2))
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=max(max(r) for r in grid) or 1)
    for r in range(2):
        for c in range(2):
            v = grid[r][c]
            dark = v > 0.6 * (max(max(x) for x in grid) or 1)
            ax.text(c, r, f"{v}\n{['TP','FN','FP','TN'][2*r+c]}", ha="center", va="center",
                    color="#ffffff" if dark else "#191919", fontsize=12)
    ax.set_xticks([0, 1], ["preserved", "not preserved"])
    ax.set_yticks([0, 1], ["preserved", "not preserved"])
    ax.set_xlabel("LLM judge", color="#666666")
    ax.set_ylabel("human", color="#666666")
    ax.set_title(f"meaning_preserved, n={n}, kappa={kappa:.2f}", loc="left", color="#191919")
    ax.tick_params(length=0, colors="#666666")
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    fig.savefig(args.out_dir / "confusion.png", dpi=150, facecolor="#ffffff")
    print("\n".join(md))
    print(f"wrote {args.out_dir / 'confusion.md'}, {args.out_dir / 'confusion.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
