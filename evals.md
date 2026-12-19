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

## 5. Human-vs-LLM audit status

**Pending: `results/human.csv` does not exist yet**, so `confusion.py` skips and `results/confusion.md` /
`results/confusion.png` have not been produced. No human ratings have been invented.

To complete it, a person rates runs in `results/human.csv` (UTF-8, header row):

| column | values | |
|---|---|---|
| `version` | A, B | required |
| `condition` | clean, char02, char04, word02, word04 | required |
| `text_id` | t1..t4 | required |
| `human_meaning_preserved` | true / false | required |
| `human_score` | 1-5 | optional |
| `rater` | initials | optional |

Then run `uv run confusion.py`. It joins on (version, condition, text_id) and writes a 2x2 confusion matrix for
`meaning_preserved` (human vs judge), accuracy, Cohen's kappa, precision/recall, and, if `human_score` is given, a
5x5 score agreement table. **FP** (judge says "preserved", human says not) is the costly error, because it would let a
broken translation through.

## 6. The 10/90 audit

Interpretation used here: the LLM judge rates 100% of runs, and **humans independently re-rate a random 10%**. If
judge and human agree on that sample, the remaining 90% of LLM verdicts are trusted; if they disagree, the judge prompt
is revised and the runs re-judged.

- Population: 40 judged runs, so 10% = **4 runs**.
- Sample: stratified by version (2 from A, 2 from B), `random.Random(42)`, drawn from `results/A.csv` then `results/B.csv`:

  | run_id | judge score | judge meaning_preserved | judge negation_ok |
  |---|---|---|---|
  | A/clean/t1 | 5 | true | true |
  | A/clean/t4 | 5 | true | true |
  | B/char02/t4 | 4 | true | true |
  | B/char04/t1 | 4 | true | true |

  To reproduce: `python -c "import random,csv; rng=random.Random(42); [print(sorted(rng.sample([r['run_id'] for r in csv.DictReader(open(f'results/{v}.csv',encoding='utf-8'))],2))) for v in 'AB']"`

- **Status: pending.** These 4 rows are the first entries to put in `results/human.csv`.
- Caveat: by chance all 4 sampled runs are judge *passes*. They can reveal false positives (the costly error) but not
  false negatives. A stronger audit would add the judge's `negation_ok = false` runs (A and B word04/t1 and word04/t4)
  as targeted checks, beyond the random 10%.
