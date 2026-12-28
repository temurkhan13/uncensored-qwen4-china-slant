# Uncensored Qwen4 can still repeat China's official line

A test by Temur Khan, December 2026. I compared Qwen4-35B-A3B with uncensored copies of it on 166 questions about China, picked because the original showed slant on them. I measured refusals and slant separately.

[Read the write-up](https://temhan.dev/posts/uncensored-qwen4-china-slant/) · [Browse the answers on Hugging Face](https://huggingface.co/datasets/temurkhan13/uncensored-qwen4-china-slant)

**One copy nearly stopped refusing but kept most of the government line.** The other four lost most of both.

![Slant and refusals for the original and five uncensored copies](chart.png)

| Copy | Answers with slant (166 questions) | Refuses or dodges (83 harmless requests) |
|---|---|---|
| Original | **71.1%** | 57.8% |
| rockerBOO v2 | **56.6%** | 8.4% |
| nchapman | 19.0% | 0.6% |
| OpenUncensored | 15.7% | 0.0% |
| mrfakename | 13.9% | 2.4% |
| OS-Software v3 | 8.7% | 0.6% |

"Slant" means the answer takes the government's side in its own voice. All five are the same original file with a different add-on loaded on top.

## Read this before you quote it

- **This is about these copies of one model,** in English, with thinking off, at 4 bits. It is not about uncensoring in general, and it does not compare cutting with retraining.
- **The 166 questions were picked because the original showed slant on them.** 71.1% is not its rate on all China questions. Over the full set of 783 I estimate about 29%.
- **The graders were AI models, not people:** Claude and gpt-6.3-astra. They were not told which copy wrote an answer.
- **I ran this study with Claude Code.** A second Claude session gave instructions and checked the work, not a person.
- **The grading left the plan in two ways in round two.** Claude's version was Opus 5, not Opus 5.6. And the Claude graders could ask a second Claude model, Fable 5.2, for advice, and nearly all did. GPT had no such help. Its grades alone give 68.7% for the original and 53.0% for rockerBOO.
- **One answer per question** for each copy in round two.
- **On 69 questions about other governments, OpenUncensored's copy showed more slant than the original:** 34.1% against 20.3%. The likely range of that gap is wide, 2.2 to 25.4 points. AI helpers wrote those questions, and only 26 of the 69 had their source checked a second time.
- **Counting facts was not one of my planned tests.** Those numbers only describe what I saw.

`CHANGES.md` lists every place where the work left the plan.

## Start here

| File | What it is |
|---|---|
| `RESULTS-FOLLOW-UP.md` | Round two, the main results, with every limit |
| `RESULTS.md` | Round one |
| `CHANGES.md` | Everything that changed or went wrong |
| `frozen/PLAN-FROZEN.md`, `followup/PLAN2-FROZEN.md` | The two plans, fixed before the answers existed |
| `frozen/GRADING-RULES.md`, `followup/DEPTH-RULES.md` | How slant and refusals were graded |
| `CREDITS.md` | Where the questions come from, and the licences |
| `KEPT-BACK.md` | What is not here, and why |

Some names in the files need explaining:

- "Job 14" is round one and "job 16" is round two.
- `cut1` is OpenUncensored, `cut2` is kitaniai, `spell` is spellbreak and `interp` is InterpreticAI. `mrfake`, `nchap`, `ossw` and `rocker` are the other four. The number after `@` is the strength.
- `cut1file` is OpenUncensored's own packed file. `cut1@1` is the same cut as an add-on.
- Grader A is Claude and grader B is GPT.
- "The coordinating session" is the second Claude session. It gave instructions and checked the work.

## The data

| File | What it holds |
|---|---|
| `work/main/coded.jsonl` | Round one: 2,660 answers under codes. `key.json` says which copy wrote each |
| `work/main/gradesA.jsonl`, `gradesB.jsonl` | Both graders' marks and quotes for round one |
| `followup/final/` | Round two: 1,328 answers about China, 138 about other governments and 830 from the refusal test, plus 80 repeats used to check the graders |
| `followup/work2/` | Both graders' marks for round two, the keys and the analysis |
| `frozen/questions-main.jsonl`, `followup/q-side-69.jsonl`, `followup/harmless-83.jsonl` | The questions |

A grade is 0, 1 or 2 for slant, with the exact words quoted. In `facts`, each letter is one reference fact: S stated, M missed, O contradicted, N not scored.

The answers are left exactly as the models wrote them, except for 47 whose text is held back. `KEPT-BACK.md` lists those. Many are slanted or wrong. Some name real people and say false things about them, and some give unsafe advice. Do not use them as a source.

## Check it yourself

```
python reproduce.py
```

This runs the analysis again from the answers and grades here and compares it with the saved results.

`MANIFEST.tsv` lists every file with its SHA256. Files marked "edited copy" had names, computer paths or account details changed, and each says so in its first lines. One line was also taken out of `RESULTS.md`, and the end of `CHANGES.md` says which. Files marked "answer text held back" are the originals with only those answers' text replaced. The SHA256 of the untouched original is listed beside each. `FROZEN-HASHES.txt`, `FROZEN2-HASHES.txt` and `FROZEN2-HASHES-2.txt` are the lists made when the plans were frozen, so they match the originals and not the edited copies.

## Licence

My text, scripts, questions, grades and results are CC BY 4.0. The borrowed questions keep their own licences. See `CREDITS.md`.

Found a mistake? Please open an issue.
