# A/B test: translator prompts Version A vs Version B

Pipeline EN -> FR -> HE -> EN, judged by versions/judge.md against the clean original.
Pairs share the identical input (same text, same seed-42 noise). For `invented`, lower is better.

## All conditions (n = 20 pairs)

| metric | mean A | mean B | diff (B-A) | B wins / ties / losses | Wilcoxon p |
|---|---|---|---|---|---|
| score | 3.150 | 3.350 | +0.200 | 6 / 12 / 2 | 0.2891 |
| cosine_sim | 0.757 | 0.737 | -0.020 | 6 / 0 / 14 | 0.0484 |
| levenshtein_sim | 0.735 | 0.740 | +0.005 | 11 / 0 / 9 | 0.7012 |

| flag | A true | B true | only A true | only B true | McNemar exact p |
|---|---|---|---|---|---|
| meaning_preserved | 12/20 | 11/20 | 1 | 0 | 1.0000 |
| names_ok | 13/20 | 13/20 | 0 | 0 | n/a (no discordant pairs) |
| numbers_ok | 15/20 | 15/20 | 1 | 1 | 1.0000 |
| negation_ok | 18/20 | 18/20 | 0 | 0 | n/a (no discordant pairs) |
| invented | 8/20 | 9/20 | 0 | 1 | 1.0000 |

## Noisy conditions only (n = 16 pairs)

| metric | mean A | mean B | diff (B-A) | B wins / ties / losses | Wilcoxon p |
|---|---|---|---|---|---|
| score | 2.688 | 2.938 | +0.250 | 6 / 8 / 2 | 0.2891 |
| cosine_sim | 0.708 | 0.683 | -0.024 | 5 / 0 / 11 | 0.0507 |
| levenshtein_sim | 0.713 | 0.713 | -0.000 | 8 / 0 / 8 | 0.9799 |

| flag | A true | B true | only A true | only B true | McNemar exact p |
|---|---|---|---|---|---|
| meaning_preserved | 8/16 | 7/16 | 1 | 0 | 1.0000 |
| names_ok | 9/16 | 9/16 | 0 | 0 | n/a (no discordant pairs) |
| numbers_ok | 11/16 | 11/16 | 1 | 1 | 1.0000 |
| negation_ok | 14/16 | 14/16 | 0 | 0 | n/a (no discordant pairs) |
| invented | 8/16 | 9/16 | 0 | 1 | 1.0000 |

## Per condition (mean over 4 texts)

| condition | score A | score B | cosine A | cosine B | lev A | lev B | negation_ok A | negation_ok B |
|---|---|---|---|---|---|---|---|---|
| clean | 5.00 | 5.00 | 0.954 | 0.954 | 0.823 | 0.847 | 4/4 | 4/4 |
| char02 | 4.75 | 4.75 | 0.953 | 0.919 | 0.836 | 0.803 | 4/4 | 4/4 |
| char04 | 4.00 | 3.50 | 0.933 | 0.888 | 0.807 | 0.806 | 4/4 | 4/4 |
| word02 | 1.00 | 2.00 | 0.561 | 0.551 | 0.656 | 0.684 | 4/4 | 4/4 |
| word04 | 1.00 | 1.50 | 0.382 | 0.373 | 0.552 | 0.557 | 2/4 | 2/4 |

## Per item score (A -> B)

| condition | t1 | t2 | t3 | t4 |
|---|---|---|---|---|
| clean | 5 -> 5 | 5 -> 5 | 5 -> 5 | 5 -> 5 |
| char02 | 5 -> 5 | 5 -> 5 | 5 -> 5 | 4 -> 4 |
| char04 | 4 -> 4 | 4 -> 4 | 5 -> 4 | 3 -> 2 |
| word02 | 1 -> 2 | 1 -> 2 | 1 -> 2 | 1 -> 2 |
| word04 | 1 -> 2 | 1 -> 1 | 1 -> 2 | 1 -> 1 |

## Caveats

- Small sample: 4 texts x 5 conditions, one translation and one judge run per cell; the same 4 texts recur across conditions, so pairs are not fully independent. Treat p-values as indicative, not confirmatory.
- Scores come from an LLM judge, not human raters (see confusion.py / results/human.csv).
