# Audit

Run 20 Dec 2026, 16:33 ET on commit `e8879df` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 62. Cost: $1.0871. Findings: 14 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `FINDINGS.md`

- It says the runner's form gave 3.7 against 4.1, 'a difference of −1.7 (−2.2 to −1.2)', but the answer-form run puts that same comparison at −0.4 with an interval that includes 0, and −1.7 belongs to the free-text pair.
  - Property: **linked**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "Difference -0.4 (95% interval -0.9 to +0.1): no clear difference."
- It concludes that 'a form always weakens an effect of this kind' and that every earlier runner result should be cut by half, from one trial on one question, while the envelope trial that FINDINGS.md itself cites found the step's form gave the biggest gap, not a weaker one.
  - Property: **measured**
  - Evidence, in `trials/envelope/REPORT.md`: "The step's format did not weaken the effect, as predicted; if anything it showed the biggest gap."

## `README.md`

- It says the answer-form trial used 20 copies a version, but the run used 40.
  - Property: **linked**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "40 fresh copies of haiku (claude-haiku-5-5) per version answered each question once"
- It says naming the researchers helped 'about half as much' through the runner's form as in free text, but trials/README.md records −1.7 in free text against −0.4 through the form, and ARCHITECTURE.md calls the weakening about fourfold.
  - Property: **consistent**
  - Evidence, in `trials/README.md`: "the researchers sentence moved the answer by −1.7 in free text and by −0.4 through the form"
- It tells a newcomer to add a line to ops/audit/REQUEST.md to ask for an audit, but no such file exists and ARCHITECTURE.md says a request is a file under ops/audit/requests/.
  - Property: **current**
  - Evidence, in `ARCHITECTURE.md`: "> ops/audit/requests/now.md"
- It says a refused push is tried three times, but ARCHITECTURE.md's state table (and the code's 'refused twice') says it is tried twice and never a third time.
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "the push is not tried a third time"
- It says 'Every run counts, failed ones included', but the answer-form run redraws replies that do not fit the form and leaves replies with no number out of the means.
  - Property: **consistent**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "A reply that does not fit the form is drawn again, and a free-text reply never is."

## `ARCHITECTURE.md`

- It says the workflow that wakes the machine runs on a push to main that touches ops/*/requests/, but operation.yml triggers only on two test/audit-… branches, so a newcomer who pushes a request to main as instructed starts nothing.
  - Property: **current**
  - Evidence, in `.github/workflows/operation.yml`: "branches: [test/audit-current-2026-12-21, test/audit-candidate-2026-12-21]"
- It says it describes the code as it stood on 20 December 2026, but it records changes made on 21 December 2026.
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "The last change, on 21 December 2026"

## `BACKLOG.md`

- It speaks of 'the three patterns', but FINDINGS.md holds two patterns and a lead, and says the third was removed from the patterns because it rested on one problem.
  - Property: **consistent**
  - Evidence, in `FINDINGS.md`: "It was listed as pattern 3 until an audit on 18 December pointed at the rule."
- It says the trials that carry the patterns can now be rerun through `python3 -m ops.trial` because it runs every trial.yaml, but own-tasks-free, own-tasks-reask, key-errors and quota have only a run.py and no trial.yaml, and the workflow runs those through their own runner.
  - Property: **checked**
  - Evidence, in `.github/workflows/trial.yml`: "a trial with stages of its own brings its own runner"

## `trials/README.md`

- It dates the quota trial 'Run, 19 Dec 2026', but its run folder and chart are 2026-12-18-1917 (the table dates other rows by the run folder's ET date).
  - Property: **consistent**
  - Evidence, in `trials/quota/REPORT.md`: "runs/2026-12-18-1917/quota.svg"

## `INBOX.md`

- It says the rebuild 'grew the code by more than a third' and points to BACKLOG.md for the counts, but BACKLOG.md gives about 1,100 lines growing to about 5,150, nearly fivefold.
  - Property: **consistent**
  - Evidence, in `BACKLOG.md`: "The tracked code went from about 1,100 lines to about 5,150 in three days"

## `CONVENTIONS.md`

- It says that within core and infra a failure is a returned value, but ARCHITECTURE.md says an infra file write that fails raises.
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "a file write that fails raises"

## Nothing wrong

`GLOSSARY.md`, `CRITERIA.md`, `RESEARCH.md`, `ops/audit/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/code/instruction.md`, `ops/eng/test/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`, `trials/forecast-record/REPORT.md`, `trials/forecast-cells/REPORT.md`, `trials/forecast-articulate/REPORT.md`, `trials/own-tasks-free/REPORT.md`, `trials/forecast-sweep/REPORT.md`, `trials/key-errors/REPORT.md`, `trials/skillsbench-3d-scan-calc/REPORT.md`, `trials/skillsbench-protein-expression-analysis/REPORT.md`, `trials/skillsbench-sales-pivot-analysis/REPORT.md`, `trials/own-case-relation-testing/REPORT.md`, `trials/established-question/REPORT.md`, `trials/run-it/REPORT.md`
