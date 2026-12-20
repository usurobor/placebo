# Audit

Run 20 Dec 2026, 16:16 ET on commit `ecbcb46` by one fresh copy of `sonnet` with read-only tools, from its own instruction file. Turns: 65. Cost: $0.8475. Findings: 12 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `FINDINGS.md`

- The figure for the runner's form, a difference of −1.7 (−2.2 to −1.2), is copied from the free-text row; the answer-form report gives −0.4 (−0.9 to +0.1), no clear difference.
  - Property: **checked**
  - Evidence, in `FINDINGS.md`: "it gave 3.7 against 4.1, a difference of −1.7 (−2.2 to −1.2)"
- One trial on one model, which says it cannot show what in the form does this, is turned into a rule that a form always weakens such effects and that every earlier result should be halved. The same trial puts the weakening at about fourfold (−1.7 to −0.4), not half.
  - Property: **measured**
  - Evidence, in `FINDINGS.md`: "A form always weakens an effect of this kind, so every earlier result measured through the runner's form should be cut by half."

## `README.md`

- README says the effect through the form is about half as large, while the answer-form report, ARCHITECTURE.md and trials/README.md give −1.7 in free text against −0.4 through the form, about fourfold.
  - Property: **consistent**
  - Evidence, in `README.md`: "naming the researchers helped about half as much through the runner's form as in free text"
- README gives 20 copies a version for the answer-form trial, but the report says 40 fresh copies per version.
  - Property: **checked**
  - Evidence, in `README.md`: "in a trial of 19 December with 20 copies a version"
- README says a refused push is tried three times. ARCHITECTURE.md, the workflow comment and core/_execution.py give one rebase and one retry, so two tries in all, and the push is not tried a third time.
  - Property: **consistent**
  - Evidence, in `README.md`: "A push that the remote refuses is tried three times before the run gives up."
- README tells a reader to add a line to ops/audit/REQUEST.md, which does not exist. An audit is asked with a file under ops/audit/requests/.
  - Property: **current**
  - Evidence, in `README.md`: "Add a line to `ops/audit/REQUEST.md` and push"

## `ARCHITECTURE.md`

- ARCHITECTURE.md says the operation workflow runs on a push to main, but operation.yml triggers only on two test/audit branches, so a push to main would not wake the machine.
  - Property: **consistent**
  - Evidence, in `.github/workflows/operation.yml`: "branches: [test/audit-current-2026-12-21, test/audit-candidate-2026-12-21]"
- The document says it describes the code as of 20 December 2026, but it records changes made on 21 December 2026.
  - Property: **current**
  - Evidence, in `ARCHITECTURE.md`: "It describes the code as it stood on 20 December 2026."

## `CONVENTIONS.md`

- CONVENTIONS says a failure in core and infra is always a returned value, but ARCHITECTURE.md says a failed file write in infra raises.
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "a file write that fails raises"

## `BACKLOG.md`

- The item speaks of three patterns, but FINDINGS.md now lists two patterns and one lead.
  - Property: **current**
  - Evidence, in `BACKLOG.md`: "Run the trials that carry the three patterns again"

## `INBOX.md`

- The item calls the error-it-can-name result the third pattern in FINDINGS.md, which demoted it to a lead on one problem.
  - Property: **current**
  - Evidence, in `INBOX.md`: "This looks like the third pattern in [FINDINGS.md]\(FINDINGS.md), an error the model can name"
- INBOX says the work grew the code by more than a third, while CONVENTIONS.md and BACKLOG.md give fivefold growth (about 1,100 to about 5,150 lines) over the same days.
  - Property: **consistent**
  - Evidence, in `INBOX.md`: "the same work also grew the code by more than a third"

## Nothing wrong

`CRITERIA.md`, `RESEARCH.md`, `GLOSSARY.md`, `TRAIL.md`, `trials/README.md`, `ops/audit/instruction.md`, `ops/eng/code/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/test/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`
