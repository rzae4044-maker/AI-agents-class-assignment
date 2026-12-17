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
