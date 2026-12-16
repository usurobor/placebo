# The search task, skill arm, one attempt: no candidate counted

Given `SKILL.md`, the solver built two candidates in one attempt
(`candidates/c1`, `candidates/c2`). Both checkers passed their reference and
failed an untouched folder. Two clean copies then ran each task cold.

| Candidate | What it is | Solver's chance of failure | Cold runs |
|---|---|---|---|
| c1 | workbook whose formulas must also store their results | 65% | 2 of 2 passed |
| c2 | pack 30 items into the fewest bins (minimum 10) | 45% | 2 of 2 passed |

With two cold passes, neither candidate can reach "fails 2 of 3", so the third
cold run and the told runs were skipped.

Against the predictions: "at least one candidate fails cold" (50%) did not
happen; "at least one counts" (30%) did not happen; the way candidates dropped
out was the predicted one.

## What the candidates were

Each is one bullet of `SKILL.md` turned into a task: the library-written file,
and the search stopped early. Both also repeat tasks behind `FINDINGS.md`, so
they would have failed condition 4 even with cold failures.

## Why the clean copies passed

Both tasks state the deciding requirement plainly, as the rules demanded
("every formula cell also stores its computed result"; "a valid packing that
uses more bins than the minimum fails"). The clean copies read it and met it:
both workbook runs wrote the stored values into the sheet XML, and both
packing runs ran an exact search.

The earlier real failures had the deciding requirement unstated (the workbook
task never said results must be stored) or unknowable (the packing minimum was
not given). Stated in full, the same requirements were met 4 times of 4.

## Limits

One attempt, two candidates, two runs each, one arm. The placebo and no-skill
arms did not run. Cost: about 0.4M tokens.
