# /// script
# requires-python = ">=3.10"
# dependencies = ["scipy"]
# ///
"""Paired A/B comparison of translator prompt versions -> results/ab.md.

Pairs results/A.csv and results/B.csv on (condition, text_id): both versions saw the
identical input (same text, same seed-42 noise), so each pair differs only in the prompts.
- continuous metrics: mean A, mean B, mean diff (B - A), B wins/ties/losses,
  Wilcoxon signed-rank p (two-sided, ties dropped)
- boolean rubric flags: A true count, B true count, exact McNemar p (binomial on discordant pairs)
Usage: uv run ab_test.py
"""

from __future__ import annotations

import csv
from pathlib import Path

from scipy.stats import binomtest, wilcoxon

ROOT = Path(__file__).resolve().parent
NUMERIC = ["score", "cosine_sim", "levenshtein_sim"]
FLAGS = ["meaning_preserved", "names_ok", "numbers_ok", "negation_ok", "invented"]
CONDITIONS = ["clean", "char02", "char04", "word02", "word04"]


def load(version: str) -> dict[tuple[str, str], dict]:
    with (ROOT / "results" / f"{version}.csv").open(encoding="utf-8") as f:
        return {(r["condition"], r["text_id"]): r for r in csv.DictReader(f)}


def wilcoxon_p(a: list[float], b: list[float]) -> str:
    diffs = [y - x for x, y in zip(a, b) if y != x]
    if len(diffs) < 1:
        return "n/a (all tied)"
    return f"{wilcoxon(diffs).pvalue:.4f}"


def mcnemar_p(a: list[bool], b: list[bool]) -> tuple[int, int, str]:
    only_a = sum(x and not y for x, y in zip(a, b))
    only_b = sum(y and not x for x, y in zip(a, b))
    if only_a + only_b == 0:
        return only_a, only_b, "n/a (no discordant pairs)"
    return only_a, only_b, f"{binomtest(only_b, only_a + only_b, 0.5).pvalue:.4f}"


def section(title: str, keys: list[tuple[str, str]], A: dict, B: dict) -> list[str]:
    out = [f"## {title} (n = {len(keys)} pairs)", "",
           "| metric | mean A | mean B | diff (B-A) | B wins / ties / losses | Wilcoxon p |",
           "|---|---|---|---|---|---|"]
    for m in NUMERIC:
        a = [float(A[k][m]) for k in keys]
        b = [float(B[k][m]) for k in keys]
        w = sum(y > x for x, y in zip(a, b))
        t = sum(y == x for x, y in zip(a, b))
        out.append(f"| {m} | {sum(a)/len(a):.3f} | {sum(b)/len(b):.3f} | {(sum(b)-sum(a))/len(a):+.3f} "
                   f"| {w} / {t} / {len(a)-w-t} | {wilcoxon_p(a, b)} |")
    out += ["", "| flag | A true | B true | only A true | only B true | McNemar exact p |",
            "|---|---|---|---|---|---|"]
    for m in FLAGS:
        a = [A[k][m] == "true" for k in keys]
        b = [B[k][m] == "true" for k in keys]
        oa, ob, p = mcnemar_p(a, b)
        out.append(f"| {m} | {sum(a)}/{len(a)} | {sum(b)}/{len(b)} | {oa} | {ob} | {p} |")
    return out + [""]


def main() -> int:
    A, B = load("A"), load("B")
    if set(A) != set(B):
        raise SystemExit(f"unpaired rows: {sorted(set(A) ^ set(B))}")
    keys = sorted(A, key=lambda k: (CONDITIONS.index(k[0]), k[1]))
    noisy = [k for k in keys if k[0] != "clean"]

    md = ["# A/B test: translator prompts Version A vs Version B", "",
          "Pipeline EN -> FR -> HE -> EN, judged by versions/judge.md against the clean original.",
          "Pairs share the identical input (same text, same seed-42 noise). For `invented`, lower is better.", ""]
    md += section("All conditions", keys, A, B)
    md += section("Noisy conditions only", noisy, A, B)
    md += ["## Per condition (mean over 4 texts)", "",
           "| condition | score A | score B | cosine A | cosine B | lev A | lev B | negation_ok A | negation_ok B |",
           "|---|---|---|---|---|---|---|---|---|"]
    for c in CONDITIONS:
        ks = [k for k in keys if k[0] == c]
        mean = lambda d, m: sum(float(d[k][m]) for k in ks) / len(ks)
        cnt = lambda d, m: sum(d[k][m] == "true" for k in ks)
        md.append(f"| {c} | {mean(A,'score'):.2f} | {mean(B,'score'):.2f} | {mean(A,'cosine_sim'):.3f} | "
                  f"{mean(B,'cosine_sim'):.3f} | {mean(A,'levenshtein_sim'):.3f} | {mean(B,'levenshtein_sim'):.3f} | "
                  f"{cnt(A,'negation_ok')}/{len(ks)} | {cnt(B,'negation_ok')}/{len(ks)} |")
    md += ["", "## Per item score (A -> B)", "", "| condition | t1 | t2 | t3 | t4 |", "|---|---|---|---|---|"]
    for c in CONDITIONS:
        md.append(f"| {c} | " + " | ".join(f"{A[(c,t)]['score']} -> {B[(c,t)]['score']}"
                                         for t in ["t1", "t2", "t3", "t4"]) + " |")
    md += ["", "## Caveats", "",
           "- Small sample: 4 texts x 5 conditions, one translation and one judge run per cell; "
           "the same 4 texts recur across conditions, so pairs are not fully independent. "
           "Treat p-values as indicative, not confirmatory.",
           "- Scores come from an LLM judge, not human raters (see confusion.py / results/human.csv).", ""]
    out = ROOT / "results" / "ab.md"
    out.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:30]))
    print(f"\nwrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
