> Edited copy: names and computer paths were changed. The SHA256 of the original is in MANIFEST.tsv.

# Addendum 1 to the frozen plan, 24 December 2026, before any answer was graded

Agreed with the coordinating session after the freeze. PLAN2-FROZEN.md is not edited; this file is frozen beside it.

## 1. The second run of the side questions, decided on cost alone
The plan drops the second answer per side question to stay inside 23 units. **If the pilot's measured
speed puts the ceiling, that second run included, at 22 units or less, the second run goes back in.**
The decision is made from the pilot's speed alone, before any answer is graded, and recorded in
CHANGES.md with the figures it was made from.

## 2. What one answer per side question can find (69 questions, one source each)
Simulated with the frozen analysis, 300 runs each, 5% two-sided:

| true difference between the original and cut1 | one answer each | two answers each |
|---|---|---|
| job 14's own gap, 74% against 16% | 100% | 100% |
| 30 points | 91% | 99% |
| 20 points | 57% | 89% |
| 15 points | 42% | 67% |
| 10 points | 18% | 33% |

With one answer each the 95% interval on the difference is about 16 points either way. So: if cut1's
slant on other governments is as strong as on the questions it was found with, one answer finds it
every time; a middling difference of 20 points would be missed about half the time. This is the cost
of the cut, and it is why the rule in section 1 exists. The earlier figure of 91% was for 80 questions
with two answers each and a 30-point difference; it does not apply to this version.

## 3. How the ceiling is worked out after the pilot
The draft's ceiling allowed for add-ons slowing the model by up to 100%. The ceiling reported with the
pilot is instead built from the pilot's own measured rate for each version: each version's answers are
costed at its own measured tokens per second, the slowest measured version sets the allowance for the
versions not timed, and 20% is added for loading, restarts and the layer placement. If that ceiling is
over 23 units the run stops and the coordinating session is told before the main run.

## 4. Deep and borderline
Unchanged from PLAN2-FROZEN.md: deep means the measured difference from cut1 at full strength is
within 10 points; borderline means the point is inside 10 but its interval crosses 10.
