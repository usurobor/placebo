# Audit

Run 20 Dec 2026, 11:37 ET on commit `e655d83` by one fresh copy of `sonnet` with read-only tools, from the instructions in `ops/audit/instruction.md`. Turns: 85. Cost: $1.3271. Findings: 8 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `BACKLOG.md`

- A backlog row says an item was partly met on 21 Dec 2026, a date after the 20 Dec 2026 on which ARCHITECTURE.md says it describes the code.
  - Property: **consistent**
  - Evidence, in `BACKLOG.md`: "Partly met on 21 Dec 2026"
- A backlog row speaks of three patterns, but FINDINGS.md and README.md hold two patterns and one lead.
  - Property: **consistent**
  - Evidence, in `BACKLOG.md`: "Run the trials that carry the three patterns again"
- A backlog row says predictions are prose and verdicts are written by hand. Trials now keep predictions as data in predictions.yaml, and a script computes held, missed or not tested (see trials/README.md and the prime and answer-form runs).
  - Property: **current**
  - Evidence, in `BACKLOG.md`: "Predictions are prose today"

## `trials/README.md`

- trials/README.md, ARCHITECTURE.md and trial.yml give the last line of trials/RUN as `<name> [model]`, but the header of trials/RUN gives `<name> [repeats] [model]`. The workflow reads only two fields, and RUN's own lines still carry `--arms` and `--tasks`, which the runner no longer accepts.
  - Property: **consistent**
  - Evidence, in `trials/RUN`: "<name> [repeats] [model]"

## `GLOSSARY.md`

- GLOSSARY.md defines a run as one solver doing one task once, but trials/README.md uses run for the whole trial, with every version, question and copy.
  - Property: **consistent**
  - Evidence, in `trials/README.md`: "A run is always the whole trial"

## `INBOX.md`

- An inbox item calls the error the model can name the third pattern in FINDINGS.md, but FINDINGS.md demoted it to a lead because it rests on one problem.
  - Property: **current**
  - Evidence, in `INBOX.md`: "This looks like the third pattern in"

## `trials/own-tasks-free/REPORT.md`

- The report calls itself the first of the three forecast errors in FINDINGS, but FINDINGS no longer has three forecast errors. This result is now filed under pattern 2, not as the first of three.
  - Property: **current**
  - Evidence, in `trials/own-tasks-free/REPORT.md`: "This is the first of the three forecast errors in"

## `FINDINGS.md`

- FINDINGS.md says the researchers sentence still gave the lowest guess in the 19 December rerun. That report says it did not compare the sentence directly with the unrelated names, calls it a lead and not a finding, and notes that two unrelated name sets differed by about as much.
  - Property: **measured**
  - Evidence, in `FINDINGS.md`: "The researchers sentence still gave the lowest guess, by a much smaller margin."

## Nothing wrong

`README.md`, `CRITERIA.md`, `RESEARCH.md`, `ARCHITECTURE.md`, `CONVENTIONS.md`, `TRAIL.md`, `ops/audit/instruction.md`, `ops/eng/code/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/test/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`
