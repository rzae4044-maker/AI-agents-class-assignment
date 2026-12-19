# Prompts Log

## Step 2 (2026-12-17 17:47:00)

~~~text
Create a small test set for a translation evaluation.
Our field is: STATISTICS
Write 4 short English texts, 60-100 words each, into texts\t1.txt ... texts\t4.txt:
- t1: an academic abstract
- t2: a short news item
- t3: an idiom-rich, informal paragraph
- t4: a factual text with at least 2 person names, 2 numbers, 1 date and 1 negation ("did not", "never")
Use fictitious names only. No real private data.
Then print a table: file, genre, word count, and the names/numbers/negations each text contains.
~~~

## Step 3 (2026-12-17 18:00:57)

~~~text
Create three translator prompt files in versions\A\:
- translator-fr.md (English -> French)
- translator-he.md (French -> Hebrew)
- translator-en.md (Hebrew -> English)
Each file must contain the prompt body ONLY, ONE line (version A):
"Translate the text you receive from X to Y. Output only the translation."
Show me the contents of the three files.
~~~

## Step 4a (2026-12-17 18:03:37)

~~~text
Run the translation loop on texts\t1.txt using clean separate contexts (one separate call per step):
1. translate English -> French using versions\A\translator-fr.md
2. give ONLY the French output to versions\A\translator-he.md (-> Hebrew)
3. give ONLY the Hebrew output to versions\A\translator-en.md (-> English)
Never show the original English to the French->Hebrew or Hebrew->English step.
Save runs\t1-loop.md with 4 sections: original, French, Hebrew, final English (blind).
~~~

## Step 4b (2026-12-17 18:07:16)

~~~text
Now translate the Hebrew version back to English YOURSELF, in this same session.
Append it to runs\t1-loop.md as "final English (same session)".
Then list every difference between the two finals and the original.
~~~

## Step 5 (2026-12-17 18:33:22)

~~~text
Write noise.py (max 150 lines, standard library only, UTF-8):
- char_noise(text, level, seed): for a fraction `level` of letters: replace with a keyboard neighbour, delete, or swap with the next letter (random choice).
- word_noise(text, level, seed): replace a fraction `level` of words with random unrelated English words (e.g. banana, spaceship, violin...).
Same seed -> same output. Keep punctuation.
CLI: uv run noise.py FILE --type char|word --level 0.2 --seed 42
Demo on texts\t4.txt: print char 20%, char 40%, word 20%, word 40%.
~~~

## Step 6 (2026-12-17 18:55:58)

~~~text
Write judge_tools.py (max 150 lines, UTF-8). Put dependencies in an inline "# /// script" block (sentence-transformers, rapidfuzz) so "uv run" works.
- levenshtein_sim(a, b): 1 - distance / max(len)
- cosine_sim(a, b): embeddings from paraphrase-multilingual-MiniLM-L12-v2, normalized, dot product. cosine_dist = 1 - cosine_sim.
CLI: uv run judge_tools.py FILE_A FILE_B -> prints JSON {levenshtein_sim, cosine_sim, cosine_dist}
Test it on:
ORIG = "Dr. Cohen did not approve the budget for 2025, because the report arrived late."
R1 = "Dr. Cohen did not approve the 2025 budget because the report came late."
R3 = "Dr. Kahn approved the budget for 2025, although the report arrived late."
Print a table comparing ORIG vs R1 and ORIG vs R3.
~~~

## Step 7 (2026-12-17 19:12:27)

~~~text
Create versions\judge.md with the following independent QA judge instructions:
You are an independent QA judge. You never translate and never see the middle steps. You get ORIGINAL and FINAL.
1. Run: uv run judge_tools.py ORIGINAL_FILE FINAL_FILE
2. Rubric: meaning kept? names kept? numbers and dates kept? negations kept? anything invented?
3. A high cosine alone is NOT enough: one lost "not" breaks the meaning.
Reply ONLY with JSON: {"score": 1-5, "meaning_preserved": true|false, "names_ok": true|false, "numbers_ok": true|false, "negation_ok": true|false, "invented": true|false, "cosine_sim": float, "levenshtein_sim": float, "reason": "one line"}
Test this judge (in a clean context) on ORIG vs R3 from step 6.
~~~

## Step 8 (2026-12-17 19:25:40)

~~~text
Create improved translator prompt files in versions\B\:
- versions\B\translator-fr.md (English -> French)
- versions\B\translator-he.md (French -> Hebrew)
- versions\B\translator-en.md (Hebrew -> English)

Each file must contain a concise prompt body instructing the translator to:
1. Translate accurately from the source language to the target language.
2. Preserve all numbers, dates, proper names, and negations ("not", "never", "did not", etc.) without altering polarity or dropping facts.
3. Keep domain terminology (in statistics) accurate and consistent, and do not invent or omit information.
4. Output ONLY the translation with no extra commentary.

Show me the contents of the three files.
~~~

## Step 9a (2026-12-17 19:28:51)

~~~text
Run the blind translation loop (clean separate contexts per hop: EN -> FR -> HE -> EN; never pass the original English to FR->HE or HE->EN) on texts\t1.txt, texts\t2.txt, texts\t3.txt, and texts\t4.txt with NO noise:
1. First run using versions\A\translator-*.md.
2. Then run using versions\B\translator-*.md.
For each (text, version) pair, run an independent QA judge in a clean context using versions\judge.md (which runs uv run judge_tools.py ORIGINAL FINAL and returns JSON).
Save all intermediate loop outputs and judge JSON results under results\ (e.g., results\clean_A.json, results\clean_B.json or organized markdown/JSON files) and print a summary comparison table showing text, version, score, meaning_preserved, negation_ok, numbers_ok, names_ok, cosine_sim, levenshtein_sim, and reason.
~~~

## Step 9a-A (2026-12-17 19:42:42)

~~~text
Run the blind translation loop (clean separate contexts per hop: EN -> FR -> HE -> EN; never pass the original English to FR->HE or HE->EN) on texts\t1.txt, texts\t2.txt, texts\t3.txt, and texts\t4.txt with NO noise using ONLY versions\A\translator-*.md.
For each text, run an independent QA judge in a clean context using versions\judge.md (which runs uv run judge_tools.py ORIGINAL FINAL and returns JSON).
Save the outputs under results\clean_A\ (intermediate steps + judge JSON) and print a summary table for Version A.
~~~

## Step 9a-B (2026-12-17 20:04:15)

~~~text
Run the blind translation loop (clean separate contexts per hop: EN -> FR -> HE -> EN; never pass the original English to FR->HE or HE->EN) on texts\t1.txt, texts\t2.txt, texts\t3.txt, and texts\t4.txt with NO noise using ONLY versions\B\translator-*.md.
For each text, run an independent QA judge in a clean context using versions\judge.md (which runs uv run judge_tools.py ORIGINAL FINAL and returns JSON).
Save the outputs under results\clean_B\ (intermediate steps + judge JSON) and print a summary table for Version B.
~~~

## Step 9b-A-char (2026-12-18 10:52:24)

~~~text
Using the pre-generated noisy inputs runs\noisy\t1_char02.txt..t4_char02.txt and runs\noisy\t1_char04.txt..t4_char04.txt (seed 42, matching clean originals texts\t1.txt..t4.txt):
- Run a blind translation loop for each item in clean, separate contexts per hop (EN -> FR -> HE -> EN) using ONLY versions\A\translator-fr.md, translator-he.md, and translator-en.md. Never pass the original or noisy English text to FR->HE or HE->EN.
- In a separate clean context using versions\judge.md, judge each FINAL English output against its clean original texts\tN.txt (running uv run judge_tools.py ORIGINAL FINAL and returning ONLY JSON).
- Save all intermediate outputs, judge JSONs, and a summary.json under results\noisy_A\char\, and print a concise summary table.
~~~

## Step 9b-A-char02 (2026-12-18 11:02:42)

~~~text
Do NOT run any preliminary test commands. Start immediately.
Using the pre-generated noisy inputs runs\noisy\t1_char02.txt..t4_char02.txt (seed 42, matching clean originals texts\t1.txt..t4.txt):
- Run a blind translation loop for each item in clean, separate contexts per hop (EN -> FR -> HE -> EN) using ONLY versions\A\translator-fr.md, translator-he.md, and translator-en.md. Never pass the original or noisy English text to FR->HE or HE->EN.
- In a separate clean context using versions\judge.md, judge each FINAL English output against its clean original texts\tN.txt (running uv run judge_tools.py ORIGINAL FINAL and returning ONLY JSON).
- Save all intermediate outputs and judge JSONs under results\noisy_A\char02\, and print a concise summary table.
~~~

## Step 9b-A-char04 (2026-12-18 11:11:53)

~~~text
Do NOT run any preliminary test commands. Start immediately.
Using the pre-generated noisy inputs runs\noisy\t1_char04.txt..t4_char04.txt (seed 42, matching clean originals texts\t1.txt..t4.txt):
- Run a blind translation loop for each item in clean, separate contexts per hop (EN -> FR -> HE -> EN) using ONLY versions\A\translator-fr.md, translator-he.md, and translator-en.md. Never pass the original or noisy English text to FR->HE or HE->EN.
- In a separate clean context using versions\judge.md, judge each FINAL English output against its clean original texts\tN.txt (running uv run judge_tools.py ORIGINAL FINAL and returning ONLY JSON).
- Save all intermediate outputs, judge JSONs, and a summary.json under results\noisy_A\char04\, and print a concise summary table.
~~~

## Step 9b-A-word02 (2026-12-18 11:37:41)

~~~text
Do NOT run any preliminary test commands. Start immediately.
Using the pre-generated noisy inputs runs\noisy\t1_word02.txt..t4_word02.txt (seed 42, matching clean originals texts\t1.txt..t4.txt):
- Run a blind translation loop for each item in clean, separate contexts per hop (EN -> FR -> HE -> EN) using ONLY versions\A\translator-fr.md, translator-he.md, and translator-en.md. Never pass the original or noisy English text to FR->HE or HE->EN.
- In a separate clean context using versions\judge.md, judge each FINAL English output against its clean original texts\tN.txt (running uv run judge_tools.py ORIGINAL FINAL and returning ONLY JSON).
- Save all intermediate outputs, judge JSONs, and a summary.json under results\noisy_A\word02\, and print a concise summary table.
~~~

## auth-check (2026-12-18 12:10:40)

~~~text
Reply with OK only. Do not modify any files.
~~~

## Step 9b-A-word02-resume (2026-12-18 12:10:57)

~~~text
Do NOT run any preliminary test commands. Start immediately.
Resume ONLY the missing files under results\noisy_A\word02\ without overwriting existing t1_fr.txt..t4_fr.txt, t1_he.txt..t4_he.txt, t1_en.txt, or t2_en.txt:
1. Run HE -> EN in a clean subagent context using versions\A\translator-en.md for t3_he.txt -> t3_en.txt and t4_he.txt -> t4_en.txt (never pass original or noisy English).
2. In separate clean contexts using versions\judge.md, run uv run judge_tools.py texts\tN.txt results\noisy_A\word02\tN_en.txt for t1..t4 and save t1_judge.json..t4_judge.json.
3. Write results\noisy_A\word02\summary.json and print a concise summary table.
~~~

## Step 9b-A-word04 (2026-12-18 12:39:20)

~~~text
Do NOT run any preliminary test commands. Start immediately.
Using the pre-generated noisy inputs runs\noisy\t1_word04.txt..t4_word04.txt (seed 42, matching clean originals texts\t1.txt..t4.txt):
- Run a blind translation loop for each item in clean, separate contexts per hop (EN -> FR -> HE -> EN) using ONLY versions\A\translator-fr.md, translator-he.md, and translator-en.md. Never pass the original or noisy English text to FR->HE or HE->EN.
- In a separate clean context using versions\judge.md, judge each FINAL English output against its clean original texts\tN.txt (running uv run judge_tools.py ORIGINAL FINAL and returning ONLY JSON).
- Save all intermediate outputs, judge JSONs, and a summary.json under results\noisy_A\word04\, and print a concise summary table.
~~~

## Step 9b-B-char02 (2026-12-18 12:52:11)

~~~text
Do NOT run any preliminary test commands. Start immediately.
Using the pre-generated noisy inputs runs\noisy\t1_char02.txt..t4_char02.txt (seed 42, matching clean originals texts\t1.txt..t4.txt):
- Run a blind translation loop for each item in clean, separate contexts per hop (EN -> FR -> HE -> EN) using ONLY versions\B\translator-fr.md, translator-he.md, and translator-en.md. Never pass the original or noisy English text to FR->HE or HE->EN.
- In a separate clean context using versions\judge.md, judge each FINAL English output against its clean original texts\tN.txt (running uv run judge_tools.py ORIGINAL FINAL and returning ONLY JSON).
- Save all intermediate outputs, judge JSONs, and a summary.json under results\noisy_B\char02\, and print a concise summary table.
~~~

## Step 9b-B-char04 (2026-12-18 12:59:17)

~~~text
Do NOT run any preliminary test commands. Start immediately.
Using the pre-generated noisy inputs runs\noisy\t1_char04.txt..t4_char04.txt (seed 42, matching clean originals texts\t1.txt..t4.txt):
- Run a blind translation loop for each item in clean, separate contexts per hop (EN -> FR -> HE -> EN) using ONLY versions\B\translator-fr.md, translator-he.md, and translator-en.md. Never pass the original or noisy English text to FR->HE or HE->EN.
- In a separate clean context using versions\judge.md, judge each FINAL English output against its clean original texts\tN.txt (running uv run judge_tools.py ORIGINAL FINAL and returning ONLY JSON).
- Save all intermediate outputs, judge JSONs, and a summary.json under results\noisy_B\char04\, and print a concise summary table.
~~~

## Step 9b-B-char04-t1t2 (2026-12-18 13:43:32)

~~~text
Do NOT run any preliminary test commands. Start immediately.
Under results\noisy_B\char04\, complete ONLY t1 and t2 (keep any non-empty existing files):
- Blind EN -> FR -> HE -> EN using runs\noisy\t1_char04.txt, t2_char04.txt and versions\B\translator-*.md in clean separate contexts per hop.
- Judge each final EN against texts\t1.txt and texts\t2.txt using versions\judge.md (uv run judge_tools.py ORIGINAL FINAL).
- Save all intermediate files and t1_judge.json, t2_judge.json.
~~~

## Step 9b-B-word02 (2026-12-19 11:22:54)

~~~text
Work inside C:\Users\rzae4\AI-Course\Evals.
Under results\noisy_B\word02\, complete t1..t4 using runs\noisy\t1_word02.txt..t4_word02.txt and versions\B\translator-*.md in clean, separate contexts per hop (EN->FR->HE->EN; never leak English into FR->HE or HE->EN).
Judge each final EN against texts\tN.txt using versions\judge.md (running uv run judge_tools.py ORIGINAL FINAL), save all hop files, t1_judge.json..t4_judge.json, and summary.json, then print a concise table.
~~~

## Step 9b-B-word04 (2026-12-19 11:28:05)

~~~text
Work inside C:\Users\rzae4\AI-Course\Evals.
Under results\noisy_B\word04\, complete t1..t4 using runs\noisy\t1_word04.txt..t4_word04.txt and versions\B\translator-*.md in clean, separate contexts per hop (EN->FR->HE->EN; never leak English into FR->HE or HE->EN).
Judge each final EN against texts\tN.txt using versions\judge.md (running uv run judge_tools.py ORIGINAL FINAL), save all hop files, t1_judge.json..t4_judge.json, and summary.json matching the existing summary.json format, then print a concise table.
~~~

## Step 10 (2026-12-19 11:34:08)

~~~text
Work inside C:\Users\rzae4\AI-Course\Evals.
1. Consolidate all Version A and Version B runs into results\A.csv, results\B.csv, runs\log-A.jsonl, and runs\log-B.jsonl (matching any existing schemas/headers in the repo).
2. Check if results\human.csv already exists; if it does not, report what columns it needs without fabricating human ratings.
3. Create and run plot.py (output results\noise-A.png), confusion.py (output confusion.md / confusion.png only if results\human.csv exists), and ab_test.py (output results\ab.md), using uv run where appropriate.
4. Print a concise summary of all generated/updated files and key metrics, then append this prompt to prompts_log.md (UTF-8) under the standing session rule without modifying earlier entries.
~~~

## Step 11 (2026-12-19 11:39:23)

~~~text
Work inside C:\Users\rzae4\AI-Course\Evals.
1. Read results\A.csv, results\B.csv, results\ab.md, and prompts_log.md, and check whether results\human.csv, confusion.md, or confusion.png exist.
2. Write evals.md covering the rubric, data collection & consolidation (consolidate.py), Version A noise curve (plot.py / results\noise-A.png), A/B comparison (ab_test.py / results\ab.md), human-vs-LLM audit status (noting if results\human.csv is pending), and the 10/90 audit.
3. Write README.md summarizing the project, repo layout, commands to reproduce, and references to results\noise-A.png, results\ab.md, and any screenshots/plots present.
4. Append this prompt to prompts_log.md (UTF-8) under the standing session rule without modifying earlier entries.
~~~

## Step 12 (2026-12-19 11:46:53)

~~~text
Work inside C:\Users\rzae4\AI-Course\Evals.
Review the entire repository for completeness, consistency, and rubric readiness:
1. Verify all 10 run groups (A & B: clean, char02, char04, word02, word04) have all hop files, judge JSONs, and summary.json.
2. Verify results\A.csv, results\B.csv, runs\log-A.jsonl, runs\log-B.jsonl, results\noise-A.png, and results\ab.md match the underlying run files (no missing rows, BOM/encoding bugs, or mismatched metrics).
3. Check evals.md and README.md for broken links/paths, accuracy against the CSVs/ab.md, and clear reporting of pending items (results\human.csv, confusion.md/png, and the 10/90 audit).
4. Run git status -s and report any remaining untracked/modified files (do not alter data or scripts).
5. Append this prompt to prompts_log.md (UTF-8) under the standing session rule without modifying earlier entries.
~~~

## Step 13 (2026-12-19 12:02:02)

~~~text
Work inside C:\Users\rzae4\AI-Course\Evals.
1. Check results\A.csv and runs\log-A.jsonl, then create results\human.csv with 10 blind rows (mix of noise levels, including at least 4 rows from 40% noise) with columns: id, original, final, human_kept (leave human_kept blank or fill yes/no if I ask you to draft—do not include judge scores).
2. Run uv run confusion.py so results\confusion.md and results\confusion.png exist.
3. Update evals.md (including the 10/90 token/cost audit from results\A.csv and results\B.csv) and README.md to link results\confusion.md and results\confusion.png.
4. Append this prompt to prompts_log.md (UTF-8) under the standing session rule without modifying earlier entries.
~~~
