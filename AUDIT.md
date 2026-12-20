# Audit

Run 20 Dec 2026, 16:19 ET on commit `0473a54` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 72. Cost: $0.9819. Findings: 13 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `README.md`

- The README says the researchers sentence helped about half as much through the runner's form, and says 20 copies a version. The answer-form report has 40 copies a version. It also shows the effect through the form at −0.4 with an interval that includes 0, against −1.7 in free text, which is about a quarter and not clearly different from zero.
  - Property: **checked**
  - Evidence, in `README.md`: "with 20 copies a version, naming the researchers helped about half as much through the runner's form as in free text"
- The README says a refused push is tried three times. ARCHITECTURE.md, the operation.yml comment and core/_execution.py say the push is rebased once and tried again, then refused after two tries.
  - Property: **consistent**
  - Evidence, in `README.md`: "A push that the remote refuses is tried three times before the run gives up."
- The README tells a newcomer to add a line to ops/audit/REQUEST.md. That file does not exist. An audit is asked for by a file under ops/audit/requests/.
  - Property: **current**
  - Evidence, in `README.md`: "Add a line to `ops/audit/REQUEST.md` and push; the workflow runs the audit and commits AUDIT.md."

## `FINDINGS.md`

- The difference through the form is given as −1.7 (−2.2 to −1.2), the free-text figure copied over. The answer-form report gives −0.4 (−0.9 to +0.1), no clear difference, and the quoted sentence's own averages (3.7 against 4.1) give −0.4.
  - Property: **checked**
  - Evidence, in `FINDINGS.md`: "it gave 3.7 against 4.1, a difference of −1.7 (−2.2 to −1.2)"
- One trial is stretched into a rule that a form always weakens an effect and that every earlier result should be cut by half. The same trial shows the effect cut to roughly a quarter, ARCHITECTURE.md says about fourfold, and the report says a free-text and a form version differ in more than the form.
  - Property: **measured**
  - Evidence, in `FINDINGS.md`: "A form always weakens an effect of this kind, so every earlier result measured through the runner's form should be cut by half."
- The audit count is stale. ops/audit/runs holds three tracked runs dated 20 December (012050, 113725 and 161651), and the latest commit message records a third audit of 12 findings.
  - Property: **current**
  - Evidence, in `FINDINGS.md`: "The audit has run twice through the machine, on 20 December, with 14 and 8 findings"

## `ARCHITECTURE.md`

- The document says the workflow runs on a push to main. In operation.yml the push trigger lists only the branches test/audit-current-2026-12-21 and test/audit-candidate-2026-12-21, so a push to main does not start it.
  - Property: **accurate** (proposed new)
  - Evidence, in `.github/workflows/operation.yml`: "branches: [test/audit-current-2026-12-21, test/audit-candidate-2026-12-21]"
- The document says it describes the code as it stood on 20 December 2026, and later records a change made on 21 December 2026.
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "It describes the code as it stood on 20 December 2026."

## `INBOX.md`

- The inbox calls the error-it-can-name result the third pattern. FINDINGS.md and CRITERIA.md demoted it to a lead because it rests on one problem.
  - Property: **current**
  - Evidence, in `INBOX.md`: "This looks like the third pattern in [FINDINGS.md]\(FINDINGS.md), an error the model can name"
- The inbox says BACKLOG.md has three items marked as found by an outside review. BACKLOG.md marks only one.
  - Property: **checked**
  - Evidence, in `INBOX.md`: "the three items marked as found by an outside review"

## `RESEARCH.md`

- RESEARCH.md says FINDINGS.md holds three failures and calls the error-it-can-name result the third failure. FINDINGS.md has two patterns and a lead.
  - Property: **consistent**
  - Evidence, in `RESEARCH.md`: "[FINDINGS.md]\(FINDINGS.md) holds the three failures."

## `BACKLOG.md`

- The backlog speaks of three patterns. FINDINGS.md says there are two patterns and a lead.
  - Property: **consistent**
  - Evidence, in `BACKLOG.md`: "Run the trials that carry the three patterns again"

## `ops/eng/code/instruction.md`

- The instruction says only tools/ and ops/ may change. ops/eng/code/step.py allows kernel, legacy and core as well, and the design instruction counts lines over those folders.
  - Property: **consistent**
  - Evidence, in `ops/eng/code/instruction.md`: "Files under `tools/` and `ops/` may change, except `tools/test_tools.py`"

## Nothing wrong

`GLOSSARY.md`, `CRITERIA.md`, `CONVENTIONS.md`, `TRAIL.md`, `trials/README.md`, `ops/audit/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/test/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`
