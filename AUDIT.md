# Audit

Run 20 Dec 2026, 20:18 ET on commit `a485565` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 25. Cost: $0.422. Findings: 6 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `trials/forecast-record/REPORT.md`

- The report credits the sentence of track record with removing 50 points of error, but the trial had no arm with a sentence of the same length and no record, which FINDINGS.md admits.
  - Property: **controlled**
  - Evidence, in `trials/forecast-record/REPORT.md`: "**One sentence of its own record removes about 50 points of error**"

## `README.md`

- "Take a fix" lists every line above as something that worked, but line 1 was tried with no placebo arm and line 3 rests on one problem and is only a lead; FINDINGS.md says the key-errors effect is partly a switch of method.
  - Property: **measured**
  - Evidence, in `README.md`: "Each line above names something that worked: give the model a way out, have it name its likely error first, show it its own track record"

## `FINDINGS.md`

- The finding that the form explains most of the difference goes further than the answer-form trial allows, because the free-text arms got the question alone while the form arms also got an instruction and the form, so the gap is not the form alone.
  - Property: **controlled**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "A free-text version gets the question alone. A form version gets an instruction, the form and the question, so a gap between the two is not the sample answer alone."

## `trials/prime/REPORT.md`

- The prime report says unrelated names do nothing, while FINDINGS.md says the rerun of 19 December showed they lowered the guess from 5.0 to 4.2, so they are not known to do nothing.
  - Property: **consistent**
  - Evidence, in `FINDINGS.md`: "unrelated names are not known to do nothing"
- Point 6 still gives the truth as about 0.4 after the correction in the same report lowered it to about 0.16 wrong of 10.
  - Property: **current**
  - Evidence, in `trials/prime/REPORT.md`: "2.45 wrong against about 0.4."

## `trials/own-tasks-free/REPORT.md`

- The note at the top says FINDINGS.md no longer lists three forecast errors, but the body still calls this result the first of the three forecast errors in FINDINGS.
  - Property: **consistent**
  - Evidence, in `trials/own-tasks-free/REPORT.md`: "This is the first of the three forecast errors in [FINDINGS]\(../../FINDINGS.md) seen from the other side."

## Nothing wrong

`trials/key-errors/REPORT.md`, `trials/quota/REPORT.md`, `trials/forecast-cells/REPORT.md`, `trials/forecast-sweep/REPORT.md`, `trials/forecast-articulate/REPORT.md`, `trials/own-tasks-reask/REPORT.md`, `trials/skillsbench-protein-expression-analysis/REPORT.md`, `trials/skillsbench-sales-pivot-analysis/REPORT.md`, `trials/own-case-relation-testing/REPORT.md`, `trials/established-question/REPORT.md`, `trials/envelope/REPORT.md`, `trials/one-loop/REPORT-v2.md`, `trials/skillsbench-3d-scan-calc/REPORT.md`, `trials/run-it/REPORT.md`, `trials/property-framework/REPORT.md`, `trials/own-cases/README.md`, `trials/prime/runs/2026-12-19-1201/RESULTS.md`
