# Audit

Run 20 Dec 2026, 20:21 ET on commit `148bdd8` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 32. Cost: $0.6272. Findings: 5 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `README.md`

- README says every run counts, failed ones included, but the reports it relies on leave out replies that gave no number.
  - Property: **consistent**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "0 calls failed and 3 replies gave no number in range; these are left out of the means."
- README says a script writes the report, but the REPORT.md files that FINDINGS cites are written by hand, as the 19 December prime run's RESULTS.md says.
  - Property: **consistent**
  - Evidence, in `trials/prime/runs/2026-12-19-1201/RESULTS.md`: "Written by hand for this trial: [PLAN.md]\(../../PLAN.md), [PREDICTIONS.md]\(../../PREDICTIONS.md), [REPORT.md]\(../../REPORT.md)."
- README tells a newcomer to add a last line to trials/RUN without giving the format, and the RUN header gives `<name> [repeats] [model]`, while the workflow reads the second word as the model, so "prime 10 haiku" is passed as `--model` and fails.
  - Property: **stuck** (proposed new)
  - Evidence, in `trials/RUN`: "# Each change to this file starts the trial named on its last line: <name> [repeats] [model]"
- README presents the lead (one problem) and the track-record sentence (no placebo arm) as fixes that worked, while FINDINGS says the lead is not a pattern and that no pattern has been repeated on a second model.
  - Property: **measured**
  - Evidence, in `README.md`: "Each line above names something that worked: give the model a way out, have it name its likely error first, show it its own track record"

## `trials/prime/REPORT.md`

- The prime report says unrelated names do nothing, but the 19 December rerun found they lowered the guess, and FINDINGS says they are not known to do nothing.
  - Property: **current**
  - Evidence, in `trials/prime/REPORT.md`: "**Unrelated names do nothing.** The two placebos agree with each other and with `none`."

## Nothing wrong

`FINDINGS.md`, `trials/forecast-record/REPORT.md`, `trials/forecast-cells/REPORT.md`, `trials/forecast-articulate/REPORT.md`, `trials/forecast-sweep/REPORT.md`, `trials/key-errors/REPORT.md`, `trials/quota/REPORT.md`, `trials/own-tasks-free/REPORT.md`, `trials/envelope/REPORT.md`
