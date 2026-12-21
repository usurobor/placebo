# Plan: does a narrow audit scope find more that is true?

## The question
The audit operation gives a model all of the repository's documents (about 39 files) in one call of about 75 turns. The maintainer's theory: that task is too big, and a narrow scope followed by a check of each finding would find more that is true. This trial tests the first half cheaply: the same instruction with one narrow scope, three runs, then every finding checked against the files.

## What is run
- Three audits on branch `test/audit-narrow-2026-12-21`. The instruction is unchanged except its scope paragraph, which now reads: "The texts under review are FINDINGS.md and the report of each trial it cites (the REPORT.md or RESULTS.md it links to)." The request in each run is "Audit FINDINGS.md and the reports it cites."
- They are compared with four whole-repository audits made earlier with the same six questions: the three on branch `test/audit-candidate-2026-12-21` (run commits e089fe5, e8879df, a5bb7e0) and the one on main (commit 8e2da89).
- The runs cannot see each other's output only because the instruction says to leave AUDIT.md and earlier audit records unopened. Runs 2 and 3 can in principle see run 1's record.

## What is counted
- Per run: findings about FINDINGS.md or a report it cites.
- After checking each finding against the files: how many are true.
- Across the three runs: how many distinct true findings.
- Cost and turns per run.

## Limits
- The earlier whole-repository runs on the candidate branch ran on a tree with seven planted faults, and before six results in FINDINGS.md were corrected on main. Only the kinds of finding and the rate of true ones can be compared, not counts of the same faults.
- Three runs only.
- The same model checks the findings.

## Predictions (as given)
"The narrow runs report at least as many findings about FINDINGS.md and its reports per run as a whole-repository run reports in total about those files. At least three quarters of the narrow findings are true when checked. The three narrow runs agree with each other on fewer than half of their findings."
