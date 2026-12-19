# AI-agents-class-assignment

Evaluation of a multi-agent round-trip translation pipeline, **EN -> FR -> HE -> EN**, on short statistics texts.
Each hop is a separate translator agent in a clean context, so English never reaches the FR->HE or HE->EN agents.
An independent LLM judge scores each final English text against the original. Two translator prompt versions (A:
one line, B: explicit rules to keep names, numbers and negations) are compared on clean input and under character
and word noise.

Full write-up: **[evals.md](evals.md)**, covering the rubric, data, noise curve, A/B test, human audit and 10/90 token/cost audit.

## Key results

![Version A: round-trip quality vs. input noise](results/noise-A.png)

- **Character noise is mostly absorbed** (Version A score 5.00 -> 4.00, cosine 0.95 -> 0.93 at 40%).
  **Word noise is not:** the score falls to 1.00 already at 20%, and cosine to 0.38 at 40%.
- **A vs B** ([results/ab.md](results/ab.md), 20 paired runs): mean score 3.15 vs 3.35 (p = 0.29), cosine 0.757 vs
  0.737 (p = 0.048). The rubric flags are essentially equal. B's explicit rules gave no measurable gain in keeping facts.
- **Human-vs-LLM audit: ratings pending.** A blind 10-row sample is in `results/human.csv` (4 rows at 40% noise),
  with `human_kept` still blank. [results/confusion.md](results/confusion.md) and
  [results/confusion.png](results/confusion.png) currently report 0 of 10 rated, with no agreement numbers
  (evals.md section 5).
- **10/90 token/cost audit** ([results/cost_audit.md](results/cost_audit.md)): evaluation takes about 22-25% of spend,
  not 10%, because there is one judge call per three translation calls. Judging a random ~33-40% of runs, or using a
  cheaper judge model, would meet the target (evals.md section 6).

## Repo layout

```
texts/t1..t4.txt              clean English originals (abstract, news, idioms, factual)
versions/A/translator-*.md    Version A translator prompts (fr, he, en)
versions/B/translator-*.md    Version B translator prompts
versions/judge.md             judge instructions + JSON rubric
noise.py                      char/word noise injection (seeded)
judge_tools.py                Levenshtein + multilingual-embedding cosine similarity
consolidate.py                per-run files -> results/{A,B}.csv, runs/log-{A,B}.jsonl
plot.py                       results/A.csv -> results/noise-A.png
ab_test.py                    paired A/B test -> results/ab.md
make_human.py                 blind 10-row human sample -> results/human.csv + results/human_key.csv
confusion.py                  judge vs human (via key) -> results/confusion.{md,png}
cost_audit.py                 10/90 token/cost audit -> results/cost_audit.md
runs/noisy/tN_{char,word}0{2,4}.txt   noisy inputs (seed 42)
runs/t1-loop.md               early blind vs same-session comparison on t1
runs/log-{A,B}.jsonl          one record per run: all hop texts + judge verdict
results/clean_{A,B}/          per run: tN_fr.txt, tN_he.txt, tN_en.txt, tN_judge.json (+ loop.md, summary.json)
results/noisy_{A,B}/<cond>/   same, for cond = char02, char04, word02, word04
results/{A,B}.csv             consolidated table, 20 rows per version
results/ab.md                 A/B test report
results/noise-A.png           Version A noise curve
results/human.csv             blind human sample: id, original, final, human_kept (to be filled yes/no)
results/human_key.csv         id -> run_id (for confusion.py; raters should not open it)
results/confusion.{md,png}    judge vs human confusion matrix (pending until human_kept is filled)
results/cost_audit.md         10/90 token/cost audit
prompts_log.md                every prompt given to the agent, in order, with timestamps
evals.md                      evaluation write-up
```

## Reproduce

Requires [uv](https://docs.astral.sh/uv/). Each script declares its own dependencies inline, so `uv run` installs them.

```sh
# 1. noisy inputs (seed 42); e.g. text t1, 20% char noise
uv run noise.py texts/t1.txt --type char --level 0.2 --seed 42 > runs/noisy/t1_char02.txt
#    (repeat for t1..t4 x {char,word} x {0.2,0.4}; the output matches the stored files apart from BOM/line endings)

# 2. similarity metrics the judge uses for one pair
uv run judge_tools.py texts/t1.txt results/clean_A/t1_en.txt

# 3. consolidate, plot, test
uv run consolidate.py
uv run plot.py
uv run ab_test.py
uv run cost_audit.py
uv run make_human.py         # only if results/human.csv doesn't exist yet; it refuses to overwrite ratings
uv run confusion.py          # reports pending until human_kept is filled with yes/no
```

The translation hops and judge verdicts were produced by LLM agents (Claude Code subagents), one fresh context per
hop and per judge, following the prompts recorded in `prompts_log.md`. They are not deterministic scripts: re-running them
produces new translations, so the stored files in `results/` are the record of these runs.

## Plots and screenshots

- [results/noise-A.png](results/noise-A.png): Version A score, cosine and Levenshtein vs. noise level
- [results/confusion.png](results/confusion.png): judge vs human confusion matrix. It currently shows the pending state
  (0 of 10 rated, "-" in every cell) and fills in when `confusion.py` is re-run after rating.
- No screenshots are in the repo; these two PNGs are its only images.
