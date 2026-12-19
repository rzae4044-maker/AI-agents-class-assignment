# Judge vs blind human rater: meaning kept?

Source: `human.csv` (blind: id, original, final, human_kept) joined via `human_key.csv`.
Human `human_kept` is compared with the LLM judge's `meaning_preserved`.
Raters: do not read this file or the key before rating; they reveal the runs and the judge verdicts.

**Rated: 0 of 10 rows.**

**Status: pending.** `human_kept` is blank in every row, so there is no human data yet. No agreement numbers are reported, and none have been invented.

| | judge: kept | judge: not kept |
|---|---|---|
| **human: kept** | - (TP) | - (FN) |
| **human: not kept** | - (FP) | - (TN) |

Next step: fill `human_kept` with `yes`/`no` in `results/human.csv`, then re-run `uv run confusion.py`.

## Rows

| id | run | human_kept | judge meaning_preserved |
|---|---|---|---|
| H01 | A/char04/t2 | (blank) | true |
| H02 | A/char02/t1 | (blank) | true |
| H03 | A/char02/t3 | (blank) | true |
| H04 | A/word04/t3 | (blank) | false |
| H05 | A/char04/t1 | (blank) | true |
| H06 | A/clean/t4 | (blank) | true |
| H07 | A/word02/t3 | (blank) | false |
| H08 | A/word04/t1 | (blank) | false |
| H09 | A/clean/t1 | (blank) | true |
| H10 | A/word02/t1 | (blank) | false |
