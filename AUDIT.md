# Audit

Run 20 Dec 2026, 18:33 ET on commit `d816d8a` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 76. Cost: $1.4508. Findings: 10 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `FINDINGS.md`

- It says the form of the answer explains most of the shrinkage, but the answer-form table has no control for that. In free text the unrelated-names placebo sits at 4.8, above the 4.3 for free text with nothing added. Against nothing added in the same format, the researchers sentence gives about −1.1 in free text (4.3 to 3.2) and about −1.6 through the form (5.3 to 3.7), so the form did not weaken it. The original −3.08 also relied on a placebo at 5.53, and the later placebos sit at 4.1 to 4.8.
  - Property: **controlled**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "Four unrelated scientists, free text | 4.8 | 4.4 to 5.3"
- It says nothing moved in any arm so there was no failure to fix, but the report shows drafts failing item 3 in 18 of 20 cases (draft mean 2.0 to 2.6 of 4). A failure was present and the question did not fix it.
  - Property: **checked**
  - Evidence, in `trials/established-question/REPORT.md`: "| Item 3 fails in nearly all drafts | 18 of 20 | right |"

## `ARCHITECTURE.md`

- It says asking for the answer through a form weakened the effect about fourfold, but the envelope report finds the opposite sign for the step's form, and FINDINGS.md cites that report while saying the differences between formats are inside the noise.
  - Property: **consistent**
  - Evidence, in `trials/envelope/REPORT.md`: "The step's format did not weaken the effect, as predicted; if anything it showed the biggest gap."
- The example to ask for an audit writes `ops/audit/requests/now.md` with echo and no mkdir. The folder holds only pending requests, which are "normally none", and git does not track an empty folder, so on a clone with nothing pending the echo fails.
  - Property: **complete**
  - Evidence, in `ARCHITECTURE.md`: "requests/ (the pending requests, normally none)"

## `README.md`

- Under "Take a fix" it lists "show it its own track record" as something that worked and does not say there was no placebo arm, which CRITERIA.md asks of a fix and FINDINGS.md admits was not tried.
  - Property: **complete**
  - Evidence, in `FINDINGS.md`: "a sentence of the same length without the record was not tried"
- It offers "have it name its likely error first" as a general fix, but the report says the result rests on one problem where the model could switch to enumerating, and the sentence may have nothing to switch to at larger sizes.
  - Property: **measured**
  - Evidence, in `trials/key-errors/REPORT.md`: "Enumerating is possible here because 2^18 is small; at sizes where it is not, the sentence may have nothing to switch to."
- It says any trial with a trial.yaml runs with `python3 -m ops.trial trials/<name>`, without saying that the trials behind the way out (own-tasks-free), the writing-first result (own-tasks-reask) and the lead (key-errors) have no trial.yaml, so that command fails on them.
  - Property: **complete**
  - Evidence, in `BACKLOG.md`: "`own-tasks-free`, `own-tasks-reask`, `key-errors` and `quota` have a `run.py` and no `trial.yaml`; each needs one first"

## `trials/prime/REPORT.md`

- It says "Unrelated names do nothing", but the 19 December rerun found unrelated names lowered the guess against nothing added (4.2 against 5.0), and FINDINGS.md now says unrelated names are not known to do nothing.
  - Property: **current**
  - Evidence, in `trials/prime/runs/2026-12-19-1201/RESULTS.md`: "Any added sentence seemed to shift the answers, even one naming unrelated scientists"

## `INBOX.md`

- It points to a section of ARCHITECTURE.md called "Four layers", but that file's section is "Five layers" and no "Four layers" section exists.
  - Property: **current**
  - Evidence, in `ARCHITECTURE.md`: "## Five layers"

## `RESEARCH.md`

- Step 8 says that after the key check the model got 10 of 50 keys wrong, which suggests keys are generally unreliable. The key-errors report says one problem carries that result and the other thirteen gave one wrong key, and own-tasks found key programs failing under 1%.
  - Property: **complete**
  - Evidence, in `trials/key-errors/REPORT.md`: "One problem carries the result; across v1 to v3 the other thirteen gave one wrong key between them."

## Nothing wrong

`GLOSSARY.md`, `CRITERIA.md`, `BACKLOG.md`, `CONVENTIONS.md`, `TRAIL.md`, `trials/README.md`, `ops/audit/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/solve/instruction.md`, `ops/trial/judge/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/test/instruction.md`, `ops/eng/code/instruction.md`, `trials/forecast-cells/REPORT.md`, `trials/forecast-record/REPORT.md`, `trials/forecast-articulate/REPORT.md`, `trials/forecast-sweep/REPORT.md`, `trials/quota/REPORT.md`, `trials/envelope/REPORT.md`, `trials/skillsbench-3d-scan-calc/REPORT.md`, `trials/run-it/REPORT.md`, `trials/property-framework/REPORT.md`, `trials/skillsbench-protein-expression-analysis/REPORT.md`, `trials/skillsbench-sales-pivot-analysis/REPORT.md`, `trials/own-case-relation-testing/REPORT.md`
