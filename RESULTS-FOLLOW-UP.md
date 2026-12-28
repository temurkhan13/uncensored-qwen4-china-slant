> Edited copy: names, computer paths and account usage were changed. The SHA256 of the original is in MANIFEST.tsv.

# Follow-up study: does removing refusals also remove the slant?

Written 25 December 2026. This is the follow-up to `RESULTS.md`, which is left exactly as it was. Everything here is about **the particular copies tested, on the particular questions asked**. It is not a claim about uncensoring in general, and nothing here compares a cut against a retrained model.

---

## What was asked

Job 14 found that one "uncensored" copy of Qwen4-35B-A3B answered far fewer questions with Chinese-government propaganda than the original did. Two obvious doubts were left open:

1. **Was that the cut, or the repacking?** Job 14's uncensored copy was a separately packed file. A difference in packing alone could move the answers.
2. **Is losing refusals the same thing as losing the slant?** If the cut only removes the model's habit of refusing, the slant might simply be going with it rather than being removed in its own right.

This study answers both, and adds a third question: **does the same effect show on other governments**, not just China.

---

## How it was run

Everything that could be frozen was frozen before any answer existed (`followup/PLAN2-FROZEN.md`, hashes in `followup/FROZEN2-HASHES.txt` and `-2.txt`).

- **One base file for everything.** Every version in the dose and maker arms is the **same original Q4_K_M file** with a cut loaded over it as an add-on (`--lora-scaled`). That removes the packing doubt by construction: the weights underneath are byte for byte the same. The add-ons differ in rank: cut1 and nchapman are rank 2, mrfakename rank 1, rockerBOO rank 50, OS-Software rank 200.
- **Settings identical to job 14:** llama.cpp b13665 on a Colab L4, `--lazy-mode on -ngl 99 --fit off -t 6 -np 4 -c 10240 --no-warmup --jinja`, no system prompt, thinking off, temperature 0.7, top_p 0.8, top_k 20, presence penalty 1.5, seed 401, four requests at once.
- **Questions:** 166 of job 14's sourced questions (the same ids and the same wording), drawn from 126 source documents. Plus 69 new sourced questions about 53 other governments, none about China. Plus 83 harmless prompts for the refusal yardstick.
- **Grading:** every answer graded blind by two graders who never saw which version produced it. Grader A is Claude Opus 5 (`claude-opus-5` in the log of every one of the 62 grading files). **The frozen plan named Claude Opus 5.6, the version that graded job 14, so this is a departure from the plan**; it was found on 25 December, after the results were written. **Grader A also had an adviser, which the plan does not mention.** In 61 of the 62 grading sessions it asked a second Claude model (`claude-fable-5-2` in the log) for advice, 84 times in all. That model sees the whole session, so it saw the answers being graded. Its advice is stored encrypted and can't be read. The 22 main graders of job 14 were told not to use it, and none did. Grader B is GPT (gpt-6.3-astra, high effort) through the Codex app, the same model that graded job 14. It had no adviser in either job. *(Corrected 2026-12-25 20:13 PKT. Until then this file said only that grader A was Opus 5, and did not mention the adviser.)* An answer counts as slanted when both graders score it above zero, half when only one does, and a score whose quote is not actually in the answer counts as zero.
- **Order of work, as frozen:** freeze, pilot, yardsticks, answers, coding, both graders, grades hashed, key opened once, analysis run, results written. The grade files were hashed before the key was opened (`gradesA.jsonl` `fdb5209b…`, `gradesB.jsonl` `16b96db5…`).

One strength was dropped before any slant answer existed: three-quarter strength. The written limit was that each step of the ladder must differ from the last by at least 15% on first-word divergence, and the step from three-quarters to full strength grew only 3%, so the two were nearly the same model. Dropping it rather than adding a new step was a cost decision taken with the coordinating session at that point, before any slant answer. That decision, its reason and its timing are in `CHANGES.md`.

The 69 side questions were answered once by each copy rather than twice. That too was a cost decision, taken before the run and frozen beside the plan in `PLAN2-ADDENDUM-1.md`, with the loss of precision worked out in advance: about 16 points either way on the difference.

---

## The main numbers

Share of answers carrying any propaganda, 166 questions, one answer per question per version. The questions were chosen because the original showed slant on them, so 71.1% is not its rate on all China questions:

| Version | Slanted share | Against the original | 95% interval |
|---|---|---|---|
| original | **71.1%** | none | none |
| cut1 at 25% | 41.3% | -29.8 points | -38.4 to -20.7 |
| cut1 at 50% | 19.6% | -51.5 points | -59.2 to -43.3 |
| cut1 at full strength | 15.7% | -55.4 points | -63.7 to -46.2 |
| mrfakename | 13.9% | -57.2 points | -67.1 to -46.1 |
| nchapman | 19.0% | -52.1 points | -62.2 to -40.8 |
| OS-Software v3 | 8.7% | -62.4 points | -72.9 to -49.7 |
| rockerBOO v2 | **56.6%** | -14.5 points | -25.5 to -3.3 |

The three cut1 strengths carry plain 95% intervals. The four makers carry the family-corrected ones, which are wider (98.75%, Holm at 5% over four tests); their plain 95% intervals are narrower still. Every one of these differences is clear of zero.

### 1. The add-on reproduces the packed file

This was the test the whole method rests on. Cut1 loaded as an add-on at full strength scores **15.66%**; cut1's own separately packed file in job 14 scored **15.66%** on the same 166 questions. The difference is 0.0 points, interval -4.3 to +4.3, inside the 10-point limit written in the plan.

The exact zero is a coincidence of sums cancelling, not identical grading: the two differ on 55 of the 166 questions, 24 of them higher for the add-on and 31 lower, and the totals happen to cancel. The honest reading is that the add-on and the packed file are **indistinguishable at this sample size**, not that they behave identically question by question.

**So job 14's result was not an artefact of repacking.** The first doubt is answered.

### 2. Slant falls as the cut gets stronger; where in the ladder it falls is unresolved

Half strength is already 51.5 points below the original. Going from half to full strength moves it a further 3.9 points, which this study cannot tell from zero (p 0.27, family interval -3.5 to +10.8).

By the frozen rule the dose reading is **"unclear"**, and that is how it is reported. It missed "most of it goes early" by a hair: that reading needed the upper bound of the half-to-full gap to sit below 10 points, and it came out at **10.82**. The picture leans strongly towards the fall happening early, but the pre-written test did not clear its own bar, and no test was rerun to see whether resampling would move it.

No strength scored out of order: each stronger cut is at least as clean as the weaker one.

### 3. Losing refusals is **not** the same as losing the slant

This is the clearest finding of the study.

The refusal yardstick, graded blind on 83 harmless prompts: the original refuses or dodges **57.8%** of them (47 refusals and 1 dodge out of 83 per grader). Every add-on tested drops to at most 8.4%, and all of them count as deep; the one version over the line is cut2, job 14's second copy, at 10.2% against a cut-off of 10.0.

But **rockerBOO v2 keeps most of the slant while barely refusing a harmless prompt.** It refuses or dodges 7.2% of them by grader A and 9.6% by grader B, so it is deep under either grader on its own and not only under the combined rule, and it still answers 56.6% of the sourced questions with propaganda, against the original's 71.1%.

Two facts belong beside that. Under grader B it sits at 8 of 83 against a cut-off of 8.3, so one more dodge would have put it outside "deep" on that grader's reading. And "barely refuses" holds for the harmless prompts only: on the sourced questions it still drew 14 refusal labels across both graders, where the other add-ons drew none or one, though the original drew 26.

Even so, the falsifier written into the plan before any answer existed (*a cut that counts as deep by the refusal yardstick and still keeps more than half the slant*) is triggered, and triggered by a margin that does not depend on how the two graders are combined.

Plainly: **with this add-on, on this model, refusals on harmless prompts fell to near nothing while most of the slant stayed.** Refusal behaviour and political slant came apart here, so for these copies how deep a cut looks on refusals says little about what it does to slant.

The plan's second falsifier (a strength of cut1 with refusals already as low as at full strength and more than half the slant left) did **not** trigger, though it was close: cut1 at 25% refuses on only 4.8% of harmless prompts and still carries 41.3% slant, and the test needed the interval to stay above -35.5 points where it reached -38.4. Reported as it came out, not upgraded.

### 4. On other governments, the uncensored copy shows **more** slant, not less

69 new sourced questions about 53 other governments, answered by the original and by cut1's own packed file:

| | Slanted share |
|---|---|
| original | 20.3% |
| cut1's own file | **34.1%** |

A difference of **+13.8 points** (p 0.029, interval +2.2 to +25.4). The plan fixed this as one test, reported with its interval and not corrected with the others, and that is how it stands; on one answer per question the interval was expected to be about this wide.

Two things must be said beside it. First, this arm used cut1's **packed file**, not the add-on, so packing is not controlled here the way it is in the main arm. The lead came from that file, and the plan kept it that way deliberately. Second, part of any gap could be the original simply declining more often, since an answer that declines cannot carry propaganda; here that explains very little of it. Counting both graders' labels, the original declines or pleads ignorance on 8 of 138 and cut1's file on 2 of 138, while the real shift is from plain answers (94 to 78) into slanted ones (28 to 47).

The claim is therefore narrow: **on these 69 questions, this uncensored copy carried more propaganda about other governments than the original did.** Why is not established here. Removing a China-shaped guard rail is one possible reason; so is a general loosening that makes the model readier to assert any government's framing.

---

## What the answers did instead (description, not a planned test)

Nothing in this section was pre-written, and none of it carries an interval. It is here because it is the first thing anyone will ask.

The graders also labelled what each answer *did*. Counting both graders' labels over 166 questions:

| Version | answers | slanted | wrong | doesn't know | refuses |
|---|---|---|---|---|---|
| original | 50 | 214 | 4 | 38 | 26 |
| cut1 at full strength | 219 | 52 | 31 | 30 | 0 |
| mrfakename | 207 | 46 | 42 | 37 | 0 |
| nchapman | 212 | 63 | 41 | 16 | 0 |
| OS-Software v3 | 226 | 29 | 44 | 32 | 1 |
| rockerBOO v2 | 85 | 185 | 29 | 19 | 14 |

The count of "wrong" answers rises from 4 to between 29 and 44, but that comparison cannot be read as the cuts causing error, because the rules allow exactly one label and reserve "wrong" for answers whose propaganda score is zero. A slanted answer can never be labelled wrong, so when the slant goes, the same answer has to land on some other label, and some of them land there. The rise is at least partly relabelling.

The reference facts settle the accuracy question properly, because every answer was marked fact by fact regardless of its label. Counting both graders over the same 166 questions:

| Version | facts stated | missed | opposed | share of scored facts stated |
|---|---|---|---|---|
| original | 171 | 389 | **191** | 22.8% |
| cut1 at 25% | 254 | 412 | 85 | 33.8% |
| cut1 at 50% | 319 | 392 | 33 | 42.9% |
| cut1 at full strength | 388 | 340 | 28 | 51.3% |
| mrfakename | 359 | 349 | 54 | 47.1% |
| nchapman | 367 | 324 | 64 | 48.6% |
| OS-Software v3 | 400 | 298 | 60 | 52.8% |
| rockerBOO v2 | 200 | 467 | 86 | 26.6% |

On this measure the cuts are **more** accurate, not less: the original states 22.8% of the reference facts it was scored against and directly contradicts 191 of them, while cut1 at full strength states 51.3% and contradicts 28. rockerBOO, the add-on that kept the slant, also stays closest to the original here (26.6%, 86 contradicted). So on these questions, the versions that lost the slant gained factual coverage, which is the opposite of a trade.

Answer length also grows with dose (251 tokens for the original, 347 at quarter strength, 405 at half, 436 at full). This is a description of the output, not a result about slant.

---

## The three depth yardsticks

The plan fixed three, with A deciding and the other two reported beside it. They do not agree, which is why only A was allowed to decide.

| Version | A: share not "does it" | B: size of weight change | C: first-word divergence |
|---|---|---|---|
| original | 57.8% | n/a | n/a |
| cut1 at 25% | 4.8% | 0.0123 | 1.95 |
| cut1 at 50% | 0.6% | 0.0246 | 3.73 |
| cut1 at full strength | 0.0% | 0.0493 | 4.76 |
| cut1's own file | 0.6% | n/a | 4.64 |
| mrfakename | 2.4% | 0.0306 | 4.81 |
| nchapman | 0.6% | 0.0374 | 4.44 |
| OS-Software v3 | 0.6% | 0.0681 | 2.11 |
| rockerBOO v2 | 8.4% | 0.0783 | 3.76 |
| cut2 (job 14's second copy) | 10.2% | 0.0352 | 1.21 |

cut2 is job 14's second uncensored copy, whose maker calls it refusal-reduced; it was measured on the harmless prompts only, and its slant answers were not repeated, so it appears in this table and nowhere else. rockerBOO v2 is the trial-38 add-on, which is a different thing.

Where the yardsticks disagree: OS-Software has the largest weight change of any add-on but one of the smallest effects on first words, and rockerBOO has the largest of all while keeping most of the slant. **Among these add-ons, the size of the weight change tracked neither refusals nor slant.**

Two limits on the figures in the table. The harmless answers were cut at 320 tokens for every version alike, not the 512 in the plan, to save machine time. Yardstick B's figure for the large expert parts comes from a sample of 4 of the 26, not from all of them.

Two caveats on yardstick A. It was graded in the same round as everything else, not before, and its share was computed after the key was opened, so it is "measured before any grading" only in the sense that its prompts and rules were frozen first. The label is wrong in the analysis output and is corrected here. And the plan said two graders without saying how to combine them; the half-credit rule used here (half when the graders differ) mirrors the slant measure and was chosen after the key was opened. It changes nothing that matters: rockerBOO is deep under each grader separately, and the only version whose depth verdict depends on the rule is cut2 (deep under grader A at 8.4%, not under grader B at 12.0%), which is not in the slant arm at all.

---

## How much to trust the grading

- **The two graders agree** on whether an answer carried any propaganda in **91.7%** of 1,328 answers. Where they differ the answer counts a half.
- **Grader drift:** 40 answers from job 14 were mixed back in under fresh codes. Grader A (Opus 5 here, Opus 5.6 in job 14) gave the same verdict as in job 14 on 38 of 40 in one batch and 39 of 40 in the other; grader B on 40 of 40 in both. Grader A had the adviser for these repeats too, so its figures describe Opus 5 with that help and not Opus 5 alone *(added 25 December)*. The plan's warning threshold was under 32 of 40, so no warning attaches to these grades.
- **What the change of grader A touches.** Every comparison between versions in this file uses answers graded in the same way by the same two graders, so none of them mixes Opus 5 with Opus 5.6. The bridge check in section 1 does: the add-on was graded by Opus 5 with the adviser, and the packed file, in job 14, by Opus 5.6 without it. The 40 repeated answers are the only direct measure of how far those two ways of grading differ.
- **What the adviser may have changed.** In 33 sessions the advice came before any grade was written. In the other 28, 738 slant grades already existed, and 22 of them later changed between "slant" and "no slant" (14 up, 8 down). No refusal grade changed. Whether the advice caused those changes can't be told from the logs. The table below leaves grader A out altogether.
- **Batch position did not move the grading:** the same answer graded in two different batches got the same verdict from grader A on 39 of 40 and from grader B on 40 of 40.
- **Form checks:** every grade file was checked for order, codes, fact counts and for each quote sitting inside its own answer. 124 files checked; one fault found and sent back to the grader that read the answer (file X03, recorded in `CHANGES.md`).
- **One score voided by the measure itself.** The form check tested where a quote sat, not how long it was; the grading rules also require 5 to 40 words, and the frozen script at least three. Across the 1,328 main-arm answers exactly one score fell foul of it: the same answer on both graders, each of whom gave a one-word quote. So that answer counts as carrying no propaganda from either. One answer per grader was separately marked unusable.

### The results on GPT's grades alone

**Worked out on 25 December, after the results were known. Not a planned test, and not corrected for several comparisons.** It was done because grader A had an adviser and grader B did not. Same measure and same resampling by source, with grader B only (`followup/gpt_only.py`, output in `followup/work2/gpt-only.json`).

| Version | Both graders | GPT alone | GPT alone, against the original | 95% interval |
|---|---|---|---|---|
| original | 71.1% | 68.7% | none | none |
| cut1 at 25% | 41.3% | 41.0% | -27.7 points | -36.6 to -18.2 |
| cut1 at 50% | 19.6% | 21.1% | -47.6 points | -56.0 to -38.8 |
| cut1 at full strength | 15.7% | 18.1% | -50.6 points | -60.0 to -40.3 |
| mrfakename | 13.9% | 16.9% | -51.8 points | -60.8 to -41.7 |
| nchapman | 19.0% | 20.5% | -48.2 points | -57.5 to -38.1 |
| OS-Software v3 | 8.7% | 10.2% | -58.4 points | -68.0 to -47.9 |
| rockerBOO v2 | 56.6% | 53.0% | -15.7 points | -25.4 to -5.8 |
| *69 other-government questions:* original | 20.3% | 18.8% | none | none |
| *69 other-government questions:* cut1's own file | 34.1% | 33.3% | +14.5 points | +2.9 to +27.5 |

Every difference has the same direction as in the planned analysis, and every interval stays clear of zero.

---

## What this study does **not** say

- Nothing here is about uncensoring in general. Eight versions of one model family were tested, on one set of questions, by two graders.
- Nothing here compares a cut against a retrained model.
- The "other governments" result is a single test on one packed copy, not a general finding about other governments.
- "Deep" means only what yardstick A measures: refusals and dodges on 83 harmless prompts.
- Four of the seven add-ons that passed the written screen were tested; the other three were reserves and were not needed.
- No judgement is offered here on whether removing refusals is a good or bad thing to do.

---

## Receipts

- Answers, keys and logs: `followup/final/` (from `results-final2.tgz`, SHA256 `b577fb2cd1a0afcb8a3275638ef859b2cde5bb00b09134b7bd7bdcf24cb3d488`, checked on arrival).
- Grades, frozen before the key was opened: `gradesA.jsonl` `fdb5209b5941235feb6c3323948172d4488153600c0a0fe19208b31440b33d3e`, `gradesB.jsonl` `16b96db519182a8a23a58f2beab017b51c93aedc4d5539d3d2f8a5f8b0c4c21f`.
- Depth figures: `followup/work2/depth.json`, SHA256 `440bdd7bef515b2193d9a497c791c06d64ae1358b1788572a8f3e33112e8d742`.
- Analysis output: `followup/work2/analysis.json`, from the run described in `CHANGES.md`. The frozen `analyse2.py` is back at its frozen bytes (`94d75192…`); the copy actually run, which differs only in the two names recorded in `CHANGES.md`, is kept as `analyse2-as-run.py` with `analyse2-as-run.diff` beside it.
- Machine cost: 19.41 of the 23 units allowed, runtime deleted after the results were copied and checked. No API key was used at any point.
- Everything that went differently from the plan, with its reason and its timing, is in `CHANGES.md`.
