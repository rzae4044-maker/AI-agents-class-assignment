# Evals: round-trip translation quality (EN -> FR -> HE -> EN)

Domain: statistics. Four short English test texts (`texts/t1.txt`..`t4.txt`): an academic abstract, a news item,
an idiom-rich informal paragraph, and a factual text with names, numbers, a date and negations.
Each text goes through three translator agents in **clean, separate contexts** (EN->FR, FR->HE, HE->EN); the
FR->HE and HE->EN hops never see English. An independent judge then compares the final English with the clean original.

Two prompt versions are compared:

| version | translator prompts | style |
|---|---|---|
| A | `versions/A/translator-{fr,he,en}.md` | one line: "Translate the text you receive from X to Y. Output only the translation." |
| B | `versions/B/translator-{fr,he,en}.md` | adds explicit rules: keep numbers, dates, proper names and negations (with language-specific examples), keep statistics terminology, invent/omit nothing |

## 1. Rubric

The judge (`versions/judge.md`) never translates and never sees the middle hops. For each ORIGINAL/FINAL pair it:

1. runs `uv run judge_tools.py ORIGINAL FINAL`, which gives
   - `levenshtein_sim` = 1 - edit distance / max length (surface form)
   - `cosine_sim` = dot product of normalised `paraphrase-multilingual-MiniLM-L12-v2` embeddings (meaning)
2. answers five rubric questions: meaning kept? names kept? numbers and dates kept? negations kept? anything invented?
3. returns JSON only: `score` (1-5), `meaning_preserved`, `names_ok`, `numbers_ok`, `negation_ok`, `invented`,
   `cosine_sim`, `levenshtein_sim`, `reason`.

Key rule: **a high cosine alone is not enough**. A single lost "not" breaks the meaning even when the embeddings
barely move, which is why the boolean rubric flags sit alongside the similarity metrics.

Measurement note: noisy runs are judged against the **clean** original. With word noise, the random words that were
substituted into the input (e.g. "spaceship", "flamingo") are faithfully translated and then flagged as
`invented = true`. In noisy conditions, that flag measures noise that came through the pipeline, not hallucination
by the translators.

## 2. Data collection & consolidation

| condition | input | noise |
|---|---|---|
| clean | `texts/tN.txt` | none |
| char02 / char04 | `runs/noisy/tN_char0X.txt` | 20% / 40% of letters: keyboard-neighbour swap, deletion or transposition |
| word02 / word04 | `runs/noisy/tN_word0X.txt` | 20% / 40% of words replaced by random unrelated English words |

Noise comes from `noise.py`, seed 42. Version A and Version B saw byte-identical inputs, so each A/B pair differs only
in the prompts. 2 versions x 5 conditions x 4 texts = **40 runs**, each with 3 hop files and 1 judge JSON:
`results/clean_{A,B}/` and `results/noisy_{A,B}/{char02,char04,word02,word04}/`.

`consolidate.py` reads the per-run `tN_judge.json` files. Those are the source of truth: the `summary.json` files differ
in format between folders, and `clean_B` judge files carry a UTF-8 BOM. It writes:

- `results/A.csv`, `results/B.csv`: 20 rows each. Columns: `run_id, version, condition, noise_type, noise_level, seed,
  text_id, genre`, the nine judge fields, then the paths of the input, original, FR, HE, final and judge files.
- `runs/log-A.jsonl`, `runs/log-B.jsonl`: one record per run with the same metadata, the prompt files used, the full
  text of every hop (`original, input, fr, he, final_en`), and the judge verdict.

An early check (Step 4b, `runs/t1-loop.md`) translated the Hebrew back to English in the same session as well as
blind. This is why every reported run uses the blind, separate-context final only.

## 3. Version A noise curve (`plot.py` -> `results/noise-A.png`)

![Version A: round-trip quality vs. input noise](results/noise-A.png)

Mean of 4 texts. The clean point (noise 0) is shared by both noise types.

| noise | score clean / 0.2 / 0.4 | cosine clean / 0.2 / 0.4 | Levenshtein clean / 0.2 / 0.4 |
|---|---|---|---|
| char | 5.00 / 4.75 / 4.00 | 0.954 / 0.953 / 0.933 | 0.823 / 0.836 / 0.807 |
| word | 5.00 / 1.00 / 1.00 | 0.954 / 0.561 / 0.382 | 0.823 / 0.656 / 0.552 |

- **Character noise is mostly absorbed.** The translators repair typos, so cosine stays at about 0.93 even at 40%.
  The score loss comes from specific facts: names garbled into new names (e.g. "Claire" -> "Elsie"), and terminology drift.
- **Word noise is not recoverable.** A substituted word is a valid word, so the translator has no signal that it is
  wrong. Version A collapses to a score of 1 on every text already at 20%.
- **Negations held up best:** Version A kept every negation except in word04, where 2 of 4 texts lost one.

## 4. A/B comparison (`ab_test.py` -> `results/ab.md`)

Paired on (condition, text), n = 20 pairs (16 noisy). Wilcoxon signed-rank test for the continuous metrics, exact
McNemar test for the rubric flags.

| condition | score A | score B | cosine A | cosine B |
|---|---|---|---|---|
| clean | 5.00 | 5.00 | 0.954 | 0.954 |
| char02 | 4.75 | 4.75 | 0.953 | 0.919 |
| char04 | 4.00 | 3.50 | 0.933 | 0.888 |
| word02 | 1.00 | 2.00 | 0.561 | 0.551 |
| word04 | 1.00 | 1.50 | 0.382 | 0.373 |
| **all (n=20)** | **3.15** | **3.35** | **0.757** | **0.737** |

- Score: B is ahead by +0.20 (better on 6 pairs, worse on 2, tied on 12; p = 0.29). All of B's wins are under word noise,
  where B's outputs were judged partially rather than wholly broken (2 vs 1).
- Cosine: B is slightly lower, -0.020 (lower on 14 of 20 pairs; p = 0.048 overall, 0.051 noisy only). The difference is small,
  and most of it comes from two char-noise texts: t3, where B paraphrased the idioms more freely (-0.084 at char02, -0.120
  at char04), and t4, where B's char04 output turned "technical audit" into "ethical audit" (-0.072). Name corruption
  under char noise hit both versions equally (`names_ok` false on the same 3 of 8 char runs).
- Rubric flags: the counts are essentially equal (meaning 12 vs 11, names 13 vs 13, numbers 15 vs 15, negation 18 vs 18;
  at most one discordant pair per flag, so every McNemar p = 1.0 or is undefined).
- **Verdict:** B's explicit "preserve names/numbers/negations" rules did **not** measurably improve fact preservation
  on this set. Both versions already kept negations and numbers on clean and char-noise input. B's only gain is a softer
  failure under word noise, which is not significant.
- Limits: 4 texts, one translation and one judge run per cell, and the same texts recur across conditions. The p-values are
  indicative only, and the judge is itself an LLM (see sections 5 and 6).

## 5. Human-vs-LLM audit (`make_human.py` -> `results/human.csv`, `confusion.py` -> `results/confusion.md`)

**Status: sample created, ratings pending (0 of 10 rated).** No human ratings have been invented.

`make_human.py` draws a **blind** sample of 10 Version A runs from `results/A.csv`: 2 per condition (clean, char02,
char04, word02, word04), texts drawn with `random.Random(42)`, rows shuffled. That gives **4 rows at 40% noise**
(2 char04, 2 word04), 4 at 20% and 2 clean. By the judge's verdicts, 6 rows pass and 4 fail, so both FP and FN can occur.

| file | columns | who sees it |
|---|---|---|
| `results/human.csv` | `id, original, final, human_kept` | the rater: no version, noise level or judge score |
| `results/human_key.csv` | `id, run_id` | `confusion.py` only; raters should not open it |

The rater reads each original/final pair and fills `human_kept` with `yes` (meaning kept) or `no`. Then
`uv run confusion.py` joins each id via the key to `results/A.csv` and compares `human_kept` with the judge's
`meaning_preserved`. It reports a 2x2 confusion matrix, accuracy and Cohen's kappa, with **FP** (judge kept a
translation the human rejected) as the costly error.

- [results/confusion.md](results/confusion.md): currently reports **pending, 0 of 10 rated**, an empty matrix, and no
  agreement numbers. It lists each id's run and judge verdict, so the rater should not read it before rating.
- [results/confusion.png](results/confusion.png): the same matrix, with "-" in every cell until ratings exist.

![Judge vs human confusion matrix (pending)](results/confusion.png)

Re-run `uv run confusion.py` after rating; partial ratings work too (blank rows are counted as pending).

## 6. The 10/90 token/cost audit (`cost_audit.py` -> `results/cost_audit.md`)

Question: does evaluation (the LLM judge) stay near **10%** of total spend, with **90%** going to production (the three
translation hops)? No token counts were logged, so [results/cost_audit.md](results/cost_audit.md) estimates them in two ways:

1. **Payload:** the text each call reads and writes, taken from the files `results/A.csv` and `results/B.csv` point to.
   Tokens are estimated as UTF-8 bytes / 4 and priced at Claude Opus 5.5 list rates ($4 / $20 per MTok in / out).
2. **Measured:** per-call totals that Claude Code reported for 32 subagent calls (noisy_B word02/word04: 24 hops,
   8 judges). These totals include the fixed agent context that each call carries.

| view | translation (3 hops) | judge | judge share |
|---|---|---|---|
| payload, A (20 runs) | 22,141 tok, $0.257 | 10,846 tok, $0.072 | 21.8% of $ |
| payload, B (20 runs) | 27,334 tok, $0.276 | 11,110 tok, $0.077 | 21.8% of $ |
| measured, per run | 89,414 tok (3 x 29,805) | 30,552 tok | 25.5% of tokens |

- **The 10/90 target is not met: evaluation takes about 22-25% of spend**, because every run gets one judge call
  per three translation calls. In the measured view, the fixed agent context (about 30k tokens per call) dominates the
  short texts, so all calls cost about the same.
- Version B's longer prompts add about 5k payload input tokens over 20 runs (+7.5% translation cost). That is small
  next to the per-call fixed context.
- Whole project (40 runs, measured): about 4.8 M tokens, roughly $1 to $19 depending on how much was cache reads.
  The input/output/cache split was not reported.
- **How to reach 10/90:** judge a random ~33-40% of runs instead of all of them, or run the judge on a cheaper model
  (Claude Haiku 5.5 is 40x cheaper per token than Opus 5.5). Either way, the human audit (section 5) is what shows that
  the judge's verdicts can be trusted on the runs it doesn't see.
