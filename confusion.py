# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Agreement between the LLM judge and a blind human rater -> results/confusion.md, results/confusion.png.

Inputs (made by make_human.py):
  results/human.csv      id, original, final, human_kept   (human_kept: yes/no; blank = not rated yet)
  results/human_key.csv  id, run_id                         (hidden from the rater)
Each id is joined via run_id to results/A.csv / results/B.csv and the human's `human_kept`
is compared with the judge's `meaning_preserved`.
- No results/human.csv: prints what is needed and writes nothing.
- Rows not rated yet: reported as pending; no agreement numbers are computed from them.
  Nothing is filled in or guessed.
Usage: uv run confusion.py [--human results/human.csv] [--key results/human_key.csv] [--out-dir results]
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
YES, NO = {"yes", "y", "true", "1"}, {"no", "n", "false", "0"}


def parse_kept(v: str, where: str) -> bool | None:
    s = (v or "").strip().lower()
    if not s:
        return None
    if s in YES:
        return True
    if s in NO:
        return False
    raise SystemExit(f"{where}: human_kept must be yes/no (or blank), got {v!r}")


def load_judge() -> dict[str, dict]:
    out = {}
    for v in ("A", "B"):
        with (ROOT / "results" / f"{v}.csv").open(encoding="utf-8") as f:
            out.update({r["run_id"]: r for r in csv.DictReader(f)})
    return out


def draw_png(path: Path, grid, title: str, pending: bool) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cce3fd", "#519ced", "#1757ac"])
    top = max(max(r) for r in grid) or 1
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    ax.imshow([[0, 0], [0, 0]] if pending else grid, cmap=cmap, vmin=0, vmax=top)
    names = [["TP", "FN"], ["FP", "TN"]]
    for r in range(2):
        for c in range(2):
            v = grid[r][c]
            label = f"-\n{names[r][c]}" if pending else f"{v}\n{names[r][c]}"
            dark = (not pending) and v > 0.6 * top
            ax.text(c, r, label, ha="center", va="center", fontsize=12, color="#ffffff" if dark else "#191919")
    for x in (0.5,):
        ax.axhline(x, color="#e6e6e6", linewidth=2)
        ax.axvline(x, color="#e6e6e6", linewidth=2)
    ax.set_xticks([0, 1], ["kept", "not kept"])
    ax.set_yticks([0, 1], ["kept", "not kept"])
    ax.set_xlabel("LLM judge (meaning_preserved)", color="#666666")
    ax.set_ylabel("human (human_kept)", color="#666666")
    ax.set_title(title, loc="left", color="#191919", fontsize=11)
    ax.tick_params(length=0, colors="#666666")
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor="#ffffff")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--human", type=Path, default=ROOT / "results" / "human.csv")
    ap.add_argument("--key", type=Path, default=ROOT / "results" / "human_key.csv")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "results")
    args = ap.parse_args()
    if not args.human.exists():
        print(f"{args.human} not found: nothing to compare. Create it with `uv run make_human.py`, "
              "then fill human_kept with yes/no.")
        return 0

    with args.human.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in ("id", "human_kept") if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"{args.human} is missing columns {missing}")
        human = list(reader)
    with args.key.open(encoding="utf-8-sig") as f:
        key = {r["id"]: r["run_id"] for r in csv.DictReader(f)}
    judge = load_judge()

    rated, pending = [], []
    for i, h in enumerate(human, start=2):
        hid = h["id"].strip()
        if hid not in key or key[hid] not in judge:
            raise SystemExit(f"{args.human}:{i}: id {hid!r} has no run in {args.key.name}")
        kept = parse_kept(h["human_kept"], f"{args.human}:{i}")
        j = judge[key[hid]]["meaning_preserved"] == "true"
        (pending if kept is None else rated).append((hid, key[hid], kept, j))

    n, total = len(rated), len(human)
    tp = sum(h and j for _, _, h, j in rated)
    tn = sum(not h and not j for _, _, h, j in rated)
    fp = sum(not h and j for _, _, h, j in rated)
    fn = sum(h and not j for _, _, h, j in rated)
    grid = [[tp, fn], [fp, tn]]

    md = ["# Judge vs blind human rater: meaning kept?", "",
          f"Source: `{args.human.name}` (blind: id, original, final, human_kept) joined via `{args.key.name}`.",
          "Human `human_kept` is compared with the LLM judge's `meaning_preserved`.",
          "Raters: do not read this file or the key before rating; they reveal the runs and the judge verdicts.", "",
          f"**Rated: {n} of {total} rows.**", ""]
    if n == 0:
        md += ["**Status: pending.** `human_kept` is blank in every row, so there is no human data yet. "
               "No agreement numbers are reported, and none have been invented.", "",
               "| | judge: kept | judge: not kept |", "|---|---|---|",
               "| **human: kept** | - (TP) | - (FN) |", "| **human: not kept** | - (FP) | - (TN) |", "",
               "Next step: fill `human_kept` with `yes`/`no` in `results/human.csv`, then re-run `uv run confusion.py`.", ""]
        title = f"meaning kept: human vs judge, 0/{total} rated (pending)"
    else:
        acc = (tp + tn) / n
        pe = ((tp + fp) * (tp + fn) + (tn + fn) * (tn + fp)) / (n * n)
        kappa = (acc - pe) / (1 - pe) if pe < 1 else float("nan")
        md += ["| | judge: kept | judge: not kept |", "|---|---|---|",
               f"| **human: kept** | {tp} (TP) | {fn} (FN) |", f"| **human: not kept** | {fp} (FP) | {tn} (TN) |", "",
               f"- accuracy {acc:.3f}, Cohen's kappa {kappa:.3f} (n = {n})",
               f"- FP (judge kept a translation the human rejected; the costly error): {fp}",
               f"- FN (judge rejected a translation the human accepted): {fn}", ""]
        title = f"meaning kept: human vs judge, n={n}/{total}, kappa={kappa:.2f}"
    md += ["## Rows", "", "| id | run | human_kept | judge meaning_preserved |", "|---|---|---|---|"]
    for hid, rid, h, j in sorted(rated + pending):
        md.append(f"| {hid} | {rid} | {'(blank)' if h is None else ('yes' if h else 'no')} | {'true' if j else 'false'} |")
    md.append("")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "confusion.md").write_text("\n".join(md), encoding="utf-8")
    draw_png(args.out_dir / "confusion.png", grid, title, pending=(n == 0))
    print(f"rated {n}/{total}; wrote {args.out_dir / 'confusion.md'} and {args.out_dir / 'confusion.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
