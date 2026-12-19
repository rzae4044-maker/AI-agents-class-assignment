"""Consolidate all clean/noisy runs per version into results/{A,B}.csv and runs/log-{A,B}.jsonl.

Source of truth: results/clean_<V>/tN_*.{txt,json} and results/noisy_<V>/<cond>/tN_*.{txt,json}.
Usage: uv run consolidate.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEXTS = ["t1", "t2", "t3", "t4"]
GENRES = {"t1": "academic_abstract", "t2": "news", "t3": "idiomatic_informal", "t4": "factual"}
CONDITIONS = ["clean", "char02", "char04", "word02", "word04"]
SEED = 42
JUDGE_KEYS = ["score", "meaning_preserved", "names_ok", "numbers_ok", "negation_ok",
              "invented", "cosine_sim", "levenshtein_sim", "reason"]
CSV_COLUMNS = ["run_id", "version", "condition", "noise_type", "noise_level", "seed", "text_id",
               "genre", *JUDGE_KEYS, "input_file", "original_file", "fr_file", "he_file",
               "final_file", "judge_file"]


def read_text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig").strip()


def build_record(version: str, condition: str, text_id: str) -> dict:
    if condition == "clean":
        out_dir, noise_type, level, seed = f"results/clean_{version}", "none", 0.0, None
        input_file = f"texts/{text_id}.txt"
    else:
        out_dir, noise_type = f"results/noisy_{version}/{condition}", condition[:4]
        level, seed = int(condition[4:]) / 10, SEED
        input_file = f"runs/noisy/{text_id}_{condition}.txt"
    files = {
        "input_file": input_file,
        "original_file": f"texts/{text_id}.txt",
        "fr_file": f"{out_dir}/{text_id}_fr.txt",
        "he_file": f"{out_dir}/{text_id}_he.txt",
        "final_file": f"{out_dir}/{text_id}_en.txt",
        "judge_file": f"{out_dir}/{text_id}_judge.json",
    }
    judge = json.loads((ROOT / files["judge_file"]).read_text(encoding="utf-8-sig"))
    missing = [k for k in JUDGE_KEYS if k not in judge]
    if missing:
        raise ValueError(f"{files['judge_file']} is missing keys {missing}")
    return {
        "run_id": f"{version}/{condition}/{text_id}",
        "version": version,
        "condition": condition,
        "noise_type": noise_type,
        "noise_level": level,
        "seed": seed,
        "text_id": text_id,
        "genre": GENRES[text_id],
        **{k: judge[k] for k in JUDGE_KEYS},
        **files,
    }


def csv_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return "" if v is None else v


def main() -> int:
    for version in ["A", "B"]:
        records = [build_record(version, c, t) for c in CONDITIONS for t in TEXTS]
        csv_path = ROOT / "results" / f"{version}.csv"
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
            w.writeheader()
            for r in records:
                w.writerow({k: csv_value(r[k]) for k in CSV_COLUMNS})
        log_path = ROOT / "runs" / f"log-{version}.jsonl"
        with log_path.open("w", encoding="utf-8", newline="\n") as f:
            for r in records:
                entry = {
                    **{k: r[k] for k in CSV_COLUMNS if k not in JUDGE_KEYS},
                    "pipeline": "EN -> FR -> HE -> EN",
                    "translator_prompts": [f"versions/{version}/translator-{x}.md" for x in ("fr", "he", "en")],
                    "judge_prompt": "versions/judge.md",
                    "texts": {
                        "original": read_text(r["original_file"]),
                        "input": read_text(r["input_file"]),
                        "fr": read_text(r["fr_file"]),
                        "he": read_text(r["he_file"]),
                        "final_en": read_text(r["final_file"]),
                    },
                    "judge": {k: r[k] for k in JUDGE_KEYS},
                }
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print(f"{version}: {len(records)} rows -> {csv_path.relative_to(ROOT)}, {log_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
