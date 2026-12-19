"""Draw the blind human-rating sample -> results/human.csv + results/human_key.csv.

10 Version A runs: 2 texts per condition (clean, char02, char04, word02, word04), drawn with
random.Random(42), then shuffled so row order reveals nothing. 4 rows are 40% noise.
human.csv shows only id, original, final and an empty human_kept column (no version, noise
or judge scores), so the rater is blind. human_key.csv maps id -> run_id for confusion.py;
raters should not open it.
Refuses to overwrite an existing human.csv (ratings may already be in it).
Usage: uv run make_human.py
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONDITIONS = ["clean", "char02", "char04", "word02", "word04"]
PER_CONDITION = 2
SEED = 42


def main() -> int:
    human, key = ROOT / "results" / "human.csv", ROOT / "results" / "human_key.csv"
    if human.exists():
        raise SystemExit(f"{human.relative_to(ROOT)} already exists; not overwriting (it may hold ratings).")
    with (ROOT / "results" / "A.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rng = random.Random(SEED)
    picked = []
    for c in CONDITIONS:
        pool = sorted((r for r in rows if r["condition"] == c), key=lambda r: r["text_id"])
        picked += rng.sample(pool, PER_CONDITION)
    rng.shuffle(picked)

    with human.open("w", encoding="utf-8", newline="") as fh, key.open("w", encoding="utf-8", newline="") as fk:
        wh = csv.writer(fh)
        wk = csv.writer(fk)
        wh.writerow(["id", "original", "final", "human_kept"])
        wk.writerow(["id", "run_id"])
        for i, r in enumerate(picked, start=1):
            rid = f"H{i:02d}"
            original = (ROOT / r["original_file"]).read_text(encoding="utf-8-sig").strip()
            final = (ROOT / r["final_file"]).read_text(encoding="utf-8-sig").strip()
            wh.writerow([rid, original, final, ""])
            wk.writerow([rid, r["run_id"]])
            print(rid, r["run_id"])
    print(f"wrote {human.relative_to(ROOT)} ({len(picked)} rows, human_kept blank) and {key.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
