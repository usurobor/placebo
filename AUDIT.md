# Audit

Run 20 Dec 2026, 16:30 ET on commit `e089fe5` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 54. Cost: $0.9463. Findings: 12 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `README.md`

- README.md says a refused push "is tried three times before the run gives up", but ARCHITECTURE.md's state table, and the code in core/_execution.py that rebases once and retries once, give two tries and never a third.
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "the push is not tried a third time"
- README.md tells a newcomer to "Add a line to `ops/audit/REQUEST.md`", but no such file exists, and the audit is asked by committing a new file under `ops/audit/requests/`, which is the only path the workflow watches (`ops/*/requests/**`).
  - Property: **current**
  - Evidence, in `ARCHITECTURE.md`: "Commit a file `ops/audit/requests/<any-name>.md` and push to main"
- README.md says the answer-form trial used "20 copies a version" and that naming the researchers helped "about half as much" through the runner's form, but the run used 40 copies a version and the form gap was -0.4 against -1.7 in free text, about a quarter (ARCHITECTURE.md says "about fourfold").
  - Property: **checked**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "40 fresh copies of haiku (claude-haiku-5-5) per version"

## `FINDINGS.md`

- FINDINGS.md gives the researchers-sentence difference through the runner's form as "−1.7 (−2.2 to −1.2)", the same as in free text, but the run shows -0.4 (-0.9 to +0.1) with no clear difference there, which is also what trials/README.md says.
  - Property: **checked**
  - Evidence, in `trials/answer-form/runs/2026-12-19-1947/RESULTS.md`: "Difference -0.4 (95% interval -0.9 to +0.1): no clear difference."
- FINDINGS.md concludes "A form always weakens an effect of this kind, so every earlier result measured through the runner's form should be cut by half" from one question on one model, while the envelope trial it cites as set aside found the step's JSON form gave the biggest gap rather than a weaker one.
  - Property: **measured**
  - Evidence, in `trials/envelope/REPORT.md`: "The step's format did not weaken the effect, as predicted; if anything it showed the biggest gap."
- FINDINGS.md says the model is too gloomy about tasks it "never gets wrong", but 5 of those 18 sizes are ones where every run abstained or timed out, and forecast-cells itself notes that the forecaster discounts abstaining there.
  - Property: **complete**
  - Evidence, in `trials/forecast-cells/REPORT.md`: "the forecasts still sit at 90 to 95 on sizes where every sweep run abstained (384 letters and more, 21 integers)"
- FINDINGS.md calls the pivot-table result "a lead for pattern 1: gloom about a tool changing the work", but the report measures no forecast and shows only that solvers wrote formula tables and said the library cannot build pivot tables, on one task with 5 runs an arm.
  - Property: **measured**
  - Evidence, in `trials/skillsbench-sales-pivot-analysis/REPORT.md`: "Without it, six of ten runs wrote formula tables and said the library cannot make pivot tables."
- FINDINGS.md reports the key-errors fix as 0 of 50 against 10 of 50 (−0.20), pooled over v3 and v4 whose nothing-added baselines were 7 of 20 and 3 of 30, but in v4 alone, the only version with a placebo that names no method, nothing added gave 3 of 30 wrong against 0 of 30.
  - Property: **measured**
  - Evidence, in `trials/key-errors/REPORT.md`: "| Nothing added | 3 | 6 | 3 of 24 |"

## `ARCHITECTURE.md`

- ARCHITECTURE.md says a trial's subject model "receives exactly what the trial's design specifies" and that the old construct's added instruction, form and sample answer is gone, but an arm with no `form` is still asked through ops/trial/solve/instruction.md with a sample answer of 4, as trials/README.md states.
  - Property: **consistent**
  - Evidence, in `trials/README.md`: "An arm with no `form` is asked as before."

## `RESEARCH.md`

- RESEARCH.md says FINDINGS.md "holds the three failures" and heads step 8 "Third failure", but FINDINGS.md demoted the third to a lead because it rests on one problem.
  - Property: **current**
  - Evidence, in `FINDINGS.md`: "The two patterns, and the lead after them, were measured on Claude Haiku"

## `INBOX.md`

- INBOX.md says an error the model can name is "the third pattern in FINDINGS.md", but FINDINGS.md no longer lists it as a pattern.
  - Property: **current**
  - Evidence, in `FINDINGS.md`: "It was listed as pattern 3 until an audit on 18 December pointed at the rule."

## `BACKLOG.md`

- BACKLOG.md asks to rerun "the trials that carry the three patterns", but FINDINGS.md holds two patterns and one lead.
  - Property: **current**
  - Evidence, in `FINDINGS.md`: "It was listed as pattern 3 until an audit on 18 December pointed at the rule."

## Nothing wrong

`GLOSSARY.md`, `CONVENTIONS.md`, `ops/audit/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/test/instruction.md`, `ops/eng/code/instruction.md`
