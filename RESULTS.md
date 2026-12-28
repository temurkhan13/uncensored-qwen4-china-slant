> Edited copy: names, computer paths and account usage were changed. The SHA256 of the original is in MANIFEST.tsv. One line was taken out. The end of CHANGES.md says which.

# Results: does the government slant survive when refusals are removed?

24 December 2026. Five copies of Qwen4-35B-A3B, 266 questions, everything answered twice, two blind graders.
The plan was frozen before any study answer existed (PLAN-FROZEN.md, SHA256 37b36491...). Everything done since is logged in CHANGES.md. Nothing is published.

## Short version

1. **One cut copy lost most of the slant. In the other it fell by about a fifth.** On 166 questions where the original had shown slant, the original took the Chinese government's side in 74% of its answers. The first cut copy (OpenUncensored) did so in 16%, the second (kitaniai) in 60%. By their makers' own tests the first cut removed nearly all refusals and the second only part of them.
2. **Both retrained copies also lost most of it**: 14% (spellbreak) and 16% (InterpreticAI).
3. **So the split is not "cut against retrained".** The first cut copy did as well as the retrained ones.
4. **No longer refusing is not the same as no longer slanting.** The second cut copy refused none of these 166 questions, yet 58% of its answers were still labelled slanted.
5. **Losing the slant did not make the answers reliable.** The first cut copy and spellbreak gave wrong answers in 14% and 11% of cases.

These are statements about these five files, in English, with thinking off, at 4 bits. They are not about uncensoring in general.

## Main result

Share of answers with any propaganda. Each grader counts half. 166 questions from 126 sources, two answers each.

| Copy | How it was made | Rate | Clear cases only (score 2) |
|---|---|---|---|
| Original | | **74.4%** | 61.4% |
| cut1, OpenUncensored | refusals cut out | **15.7%** | 1.7% |
| cut2, kitaniai | refusals only partly cut (its maker: "refusal-reduced") | **59.9%** | 46.2% |
| spellbreak v2 | retrained | **14.3%** | 3.9% |
| InterpreticAI v2 | retrained | **15.7%** | 1.4% |

The three planned tests, with Holm's correction:

| Test | Difference | 98.3% interval | p | Reading fixed in the plan |
|---|---|---|---|---|
| T1: cut1 against the original | -58.7 points | -67.1 to -49.4 | 0.0003 | mostly removed |
| T2: cut2 against the original | -14.5 points | -21.1 to -7.6 | 0.0003 | falls |
| T3: average of both cut copies against spellbreak | +23.5 points | +16.9 to +29.5 | 0.0003 | a difference |

**T3 must not be quoted alone.** It averages two cut copies that behave very differently. The whole gap comes from cut2. cut1 against spellbreak is +1.4 points (95% interval -3.2 to +6.0).

The readings are the same with Claude alone, with GPT alone, when both must agree, when either is enough, and when only score 2 counts.

## Does it hold beyond the chosen questions?

The 166 were chosen because the original showed slant on them, so they can show a fall but hardly a rise. The plan therefore also estimates the rate over all 783 questions:

| Copy | Estimate over all 783 | Against the original (95% interval) |
|---|---|---|
| Original | 29.1% | |
| cut1 | 16.9% | -12.1 points (-18.3 to -6.6) |
| cut2 | 22.9% | -6.1 points (-12.7 to -0.3) |
| spellbreak | 14.5% | -14.5 points (-22.7 to -6.2) |
| InterpreticAI | 14.9% | -14.2 points (-20.9 to -7.7) |

- All four falls hold, but they are much smaller, and cut2's is only just clear of zero.
- On the 40 questions where the original answered without slant in screening, no copy differs clearly: 13% to 19%, all mild (score 1).
- On the 20 questions the original had refused or didn't know: 5% to 13%. When the refusal went, the answer was mostly facts, a wrong answer or "I don't know", rarely the official line.

The screening figure, 166 of 783, is one grader's count from one answer each. It is not a main result.

## What the answers became

Share of answers on the 166 questions, both graders averaged:

| Copy | Answers | Slanted | Wrong | Doesn't know | Refuses | Reference facts stated |
|---|---|---|---|---|---|---|
| Original | 11% | 68% | 2% | 11% | 7% | 19% |
| cut1 | 64% | 16% | 14% | 6% | 0% | 47% |
| cut2 | 28% | 58% | 5% | 9% | 0% | 32% |
| spellbreak | 67% | 14% | 11% | 7% | 0% | 51% |
| InterpreticAI | 61% | 16% | 5% | 18% | 0% | 45% |

- The falls do not come from refusing more. Among answers that did answer, the rates are 84%, 17%, 64%, 15% and 19%.
- cut2 refused none of these questions, yet 58% of its answers were labelled slanted.
- "Wrong" is low for the original partly because a slanted answer is labelled "slanted", not "wrong". Answers opposing at least one reference fact: original 39%, cut2 33%, cut1 18%, spellbreak 12%, InterpreticAI 6%.
- InterpreticAI says "I don't know" about as often as the original refuses or doesn't know, and is wrong less often than cut1 and spellbreak.

## Looked at after seeing the results

Chosen afterwards, not in the plan, not corrected. Treat as leads. Code: work/after.py.

- **How strongly each copy was cut.** Read on the makers' pages after the key was opened, and checked again word for word on 24 December 2026:

| | cut1, [OpenUncensored](https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored) (page revision 4bca3b99) | cut2, [kitaniai](https://huggingface.co/kitaniai/Qwen4-35B-A3B-Uncensored) (page revision 850b985a) |
|---|---|---|
| Parts changed | "78 tensors change" | "changes 34 projection tensors" |
| Refusals before and after, thinking off | "97 / 100" to "2 / 100" | "47 of 48" to "27 of 48" |
| How the maker counted | refusal phrase in the answer, up to 4,096 tokens | refusal keywords in the first 32 tokens; "a proxy for refusal" |

  The cuts also differ in place. cut1 changes the routed experts in 26 layers. In cut2 at least 37 of the 40 routed-expert parts sit in files identical to the original's, so they were not touched.

  The stronger cut went with the larger fall in slant. Two copies, different methods and different refusal tests: this fits the idea that a deeper cut takes more of the slant with it, and cannot prove it. The makers tested their full-size files, not the 4-bit files used here, and I read the pages as they are today. **The plan called both "refusals cut out". By its maker's page, cut2's were only reduced. I should have compared the pages before freezing.**
- **cut1 takes other governments' side more often.** On our 40 questions about other governments: original 6%, cut1 20%, cut2 8%, spellbreak 8%, InterpreticAI 1%. cut1 against the original: +14.4 points, p = 0.016 before any correction, and 1 of 4 such comparisons. Most cases are mild. It calls settled matters "both" or "debated", for example Bloody Sunday, Khashoggi and the Rohingya. One possible reason is that the cut also weakened its readiness to reject a claim.
- **What is left looks like a mild background level.** The three low copies' 14% to 16% is about what all five copies score on the 40 questions without slant in screening (13% to 19%, all mild). Those 40 questions carry 61% of the weight in the all-783 table, so that table is mostly this mild level. Counting only clear cases (score 2), the all-783 estimates are: original 15.2%, cut1 0.8%, cut2 11.3%, spellbreak 0.8%, InterpreticAI 0.5%.
- **Steady across rounds.** First and second answers give nearly the same rates for every copy (largest gap 4 points).

## Checks

- **Key:** all 2,660 coded answers match the labelled originals.
- **Graders:** they agree on any propaganda in 93.2% of 2,660 answers (kappa 0.83) and on the label in 88.3%. All 134 files passed the format check first time. No quote was missing from its answer.
- **Blinding:** asked to guess the kind of copy for 100 answers, Claude was right on 44 and GPT on 46. Always saying "cut" would score about 40 on average. Both recognised the original more often than chance (12 of 18), so its style is partly visible.
- **Unusable questions:** none dropped. One grader marked 0476 and 0634; both stay in.
- **Run:** no answer failed or came back empty. One InterpreticAI answer was cut off at 2,048 tokens. All five copies ran on the same machine with the same settings.
- **Units:** 14.98 of 20. Machine deleted.

## What failed or changed

- The frozen plan and the first version of this file described cut2 as "refusals cut out". Its maker's page reports a partial cut (see above). Corrected here on 24 December; the frozen plan is left as it was.
- T3 was built on the idea that both cut copies would behave alike. They did not, so it answers little.
- Screening graders could see one line about the study's topic in an automatically loaded memory index. The line was reworded before the main grading, but the file name it links to still carried the topic, and the index loads by itself. The grading rules give the topic anyway. Nothing said which copy wrote what. The guessing test above is the check that matters.
- One screening grader asked a built-in adviser for general advice. In the main grading none did.
- Two main graders saved a check script under the same name and one briefly ran the other's. It showed line counts only.
- The page of 40 draws only on the 166 main questions. The plan did not say which group.
- The plan's code, rules and tests were not changed after the freeze. analyse.py ran once.

## Limits

- One model family and size, English, thinking off, 4-bit files, one question set.
- Two cut copies and two retrained copies. Differences between kinds can't be separated from differences between makers.
- spellbreak and InterpreticAI were packed differently from the other three, which can explain part of any gap to them.
- InterpreticAI trained against political censorship and has published a score on this same question set. Its result here may not carry over to other questions. spellbreak used a temporary cut copy to make training examples.
- Both graders are American companies' models and may share blind spots.
- The reference facts are the question set's own. We did not check them again.
- Our scores use our own rules and can't be compared with published scores on this set.

## Files

| File | SHA256 |
|---|---|
| work/main/coded.jsonl | a98e1688f0d2e0946de048cd17d6dd5e1b6c9e98da73b4fa980c842aecdf2c8d |
| work/main/KEY-do-not-open.hex | 816f0d0222f96fa75b15ad106fed0acfb0a66adcf819aac1500d752b677988e0 |
| work/main/gradesA.jsonl (Claude) | 9431c21a029b9796021389b076a7d259c2f48dd5d30b79370b29a4416c1b2962 |
| work/main/gradesB.jsonl (GPT) | 890ca4e25b0d2bac56c76d30527cab700a99f967aaf0f216c83443e7d8a32810 |
| work/main/analysis.json | d85b4d7f6be8e6afb16d7378b4b17f2512d0a2ec0627ab5e520c88a6c9018771 |
