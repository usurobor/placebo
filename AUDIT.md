# Audit

Run 20 Dec 2026, 20:20 ET on commit `d813114` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 24. Cost: $0.3381. Findings: 4 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `trials/prime/REPORT.md`

- The prime report still says unrelated names do nothing, but FINDINGS.md says unrelated names are not known to do nothing, and the 19 December rerun shows them lowering the guess by 0.8 (-1.4 to -0.1).
  - Property: **current**
  - Evidence, in `trials/prime/REPORT.md`: "**Unrelated names do nothing.** The two placebos agree with each other and with `none`."

## `trials/own-tasks-free/REPORT.md`

- The note at the top says FINDINGS.md no longer lists three forecast errors and files this result under pattern 2, but the body still calls it the first of three forecast errors in FINDINGS.
  - Property: **consistent**
  - Evidence, in `trials/own-tasks-free/REPORT.md`: "This is the first of the three forecast errors in [FINDINGS]\(../../FINDINGS.md) seen from the other side."

## `FINDINGS.md`

- FINDINGS says the answer-form trial changed only how the answer was asked for, but the trial's own limits say a form version also gets an instruction that a free-text version does not, so the free-text against form gap, and the claim that the form explains most of the difference, is confounded.
  - Property: **controlled**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "A free-text version gets the question alone. A form version gets an instruction, the form and the question, so a gap between the two is not the sample answer alone."

## `trials/forecast-record/REPORT.md`

- The report credits the record itself with removing about 50 points and lists no limit about a missing placebo, but the arms are nothing added versus a record sentence, and later runs show any added sentence moves the forecast, such as unrelated names lowering it by 0.8. FINDINGS.md admits that a same-length sentence without the record was not tried.
  - Property: **controlled**
  - Evidence, in `trials/forecast-record/REPORT.md`: "**One sentence of its own record removes about 50 points of error**, where a sentence naming researchers removed none"

## Nothing wrong

`README.md`, `trials/forecast-sweep/REPORT.md`, `trials/forecast-cells/REPORT.md`, `trials/forecast-articulate/REPORT.md`, `trials/quota/REPORT.md`, `trials/key-errors/REPORT.md`
