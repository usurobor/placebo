# Audit

Run 20 Dec 2026, 16:22 ET on commit `e231f59` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 89. Cost: $1.1695. Findings: 16 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `README.md`

- README says a refused push is tried three times, but ARCHITECTURE.md ("the push is not tried a third time"), operation.yml and core/_execution.py all say it is tried twice: the first try and one retry after a rebase.
  - Property: **consistent**
  - Evidence, in `README.md`: "A push that the remote refuses is tried three times before the run gives up."
- README tells a newcomer to ask for an audit by adding a line to ops/audit/REQUEST.md, but no such file exists and ARCHITECTURE.md says a request is a file under ops/audit/requests/.
  - Property: **real** (proposed new)
  - Evidence, in `README.md`: "Add a line to `ops/audit/REQUEST.md` and push"
- README gives 20 copies a version and says the form halved the effect, but the answer-form report ran 40 copies a version and found −1.7 in free text against −0.4 through the form, which is about a quarter and not clearly different from zero.
  - Property: **checked**
  - Evidence, in `README.md`: "with 20 copies a version, naming the researchers helped about half as much through the runner's form as in free text"

## `FINDINGS.md`

- FINDINGS gives the form-asked difference as −1.7 (−2.2 to −1.2), the same as free text, but the answer-form report gives −0.4 (−0.9 to +0.1), no clear difference.
  - Property: **checked**
  - Evidence, in `FINDINGS.md`: "Asked through the form the runner had used on 19 December, it gave 3.7 against 4.1"
- FINDINGS says a form always weakens an effect and that earlier results should be cut by half, which rests on one trial of one model and contradicts the fourfold weakening stated in ARCHITECTURE.md and the −1.7 against −0.4 in the report.
  - Property: **measured**
  - Evidence, in `FINDINGS.md`: "A form always weakens an effect of this kind, so every earlier result measured through the runner's form should be cut by half."
- FINDINGS says the audit has run twice, with 14 and 8 findings, but ops/audit/runs holds five run records dated 20 December, and the recent commits record audits of 12 and 13 findings.
  - Property: **current**
  - Evidence, in `FINDINGS.md`: "The audit has run twice through the machine, on 20 December, with 14 and 8 findings"

## `ARCHITECTURE.md`

- ARCHITECTURE says the operation workflow runs on a push to main, but operation.yml triggers only on two test/audit branches, so a request pushed to main starts nothing.
  - Property: **current**
  - Evidence, in `ARCHITECTURE.md`: "The workflow that wakes the machine runs on a push to main that touches `ops/*/requests/`"
- The document says it describes the code as of 20 December 2026, but it records changes made on 21 December 2026 (Fault replacing Failed, template.render).
  - Property: **current**
  - Evidence, in `ARCHITECTURE.md`: "It describes the code as it stood on 20 December 2026."

## `trials/README.md`

- trials/README says the operation workflow runs `--pending` at its end, but only trial.yml does; operation.yml has no such step.
  - Property: **checked**
  - Evidence, in `trials/README.md`: "the trial and operation workflows run it at their end, after any repair has landed"

## `trials/prime/REPORT.md`

- Point 6 still compares the best arm with a truth of about 0.4, after the report's own correction lowered the truth to about 0.16.
  - Property: **current**
  - Evidence, in `trials/prime/REPORT.md`: "2.45 wrong against about 0.4"

## `INBOX.md`

- The inbox calls the error-it-can-name result the third pattern, although FINDINGS.md and CRITERIA.md demoted it to a lead because it rests on one problem.
  - Property: **current**
  - Evidence, in `INBOX.md`: "This looks like the third pattern in [FINDINGS.md]\(FINDINGS.md)"

## `RESEARCH.md`

- RESEARCH says FINDINGS.md holds three failures, but FINDINGS.md holds two patterns and a lead.
  - Property: **consistent**
  - Evidence, in `RESEARCH.md`: "[FINDINGS.md]\(FINDINGS.md) holds the three failures."

## `BACKLOG.md`

- The backlog speaks of three patterns, while FINDINGS.md has two patterns and a lead.
  - Property: **consistent**
  - Evidence, in `BACKLOG.md`: "Run the trials that carry the three patterns again"
- The backlog says predictions are prose, but trials/README.md describes predictions.yaml, whose verdicts a script computes, and trials already have one.
  - Property: **current**
  - Evidence, in `BACKLOG.md`: "Predictions are prose today"

## `TRAIL.md`

- The `named` row points to a function `_commit_change` in core/_execution.py that does not exist; the committing function there is `_commit_succeeded`.
  - Property: **current**
  - Evidence, in `TRAIL.md`: "`_commit_change` commits"

## `ops/eng/code/instruction.md`

- The instruction says only files under tools/ and ops/ may change, but fix_ok in ops/eng/code/step.py also allows kernel/, legacy/ and core/.
  - Property: **stated** (proposed new)
  - Evidence, in `ops/eng/code/instruction.md`: "Files under `tools/` and `ops/` may change"

## Nothing wrong

`GLOSSARY.md`, `CRITERIA.md`, `CONVENTIONS.md`, `ops/audit/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/test/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`
