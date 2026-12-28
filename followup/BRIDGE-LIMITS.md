> Edited copy: names and computer paths were changed. The SHA256 of the original is in MANIFEST.tsv.

# The first-stage bridge check, written before the main run, 24 December 2026

The coordinating session's order of 24 December: run the add-on at full strength and cut1's own packed file FIRST, compare
them, and stop if they disagree, because the doses would then not describe cut1.

Compared on two measures that need no grading:
1. First-word divergence between the add-on at full strength and cut1's own packed file, over the same
   20 prompts used in the pilot. LIMIT: at most 0.106, which is 5% of the distance the cut moves the
   model from the original (2.12789 measured in the pilot). The noise floor, the same copy against
   itself, is 0.00408. They are not expected to be identical: the add-on applies the change in full
   precision over a packed original, while cut1's own file was packed after the change was applied.
2. Share of the 83 harmless prompts refused or dodged. LIMIT: within 10 points of each other.
Both must pass. If either fails, the machine is stopped and the coordinating session told.

The frozen slant bridge check is unchanged and still happens at grading: the add-on at full strength
must come within 10 points of the share measured for cut1's own file in job 14 (0.157), with the
measured noise floor for one run against an average being about 3.5 points.

## Correction, 15:25Z, before the run started
The refusal and dodge share cannot be measured at run time: yardstick A is graded by a model, later.
So the second limit above moves to grading time, unchanged at 10 points, and two run-time limits stand
in its place: at most 10% of the 83 prompts where the two models start very differently (first-word
divergence above 0.5, which is what one refusing and the other answering looks like), and mean answer
length within 25%. The first limit, mean divergence at most 0.106, is unchanged.
