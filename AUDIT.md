# Audit

Run 18 Dec 2026, 21:50 ET on commit `4994b7d` by one fresh copy of `sonnet` with read-only tools, from the instructions in `ops/audit/instruction.md`. Turns: 51. Cost: $0.6189. Findings: 3 verified, 0 unverified (quote not found in its file, left out below). Numbers checked: 62.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the stored JSON.

## `README.md`

- README says the trial report is made with no model involved, but trials/README.md and report.py say a model writes the headline, answer and meaning sections of the report and a script only checks its figures.
  - Property: **consistent**
  - Evidence, in `README.md`: "The report is generated from the records by `ops/trial/report.py`, with no model involved."

## `FINDINGS.md`

- Pattern 3 is listed as a pattern although it rests on one problem, and CRITERIA.md requires a pattern's failure to repeat on more than one task or more than one model.
  - Property: **measured**
  - Evidence, in `FINDINGS.md`: "**Open.** One problem. Whether it holds on other kinds of error."

## `trials/run-it/REPORT.md`

- The report opens with three screens, but its own table lists four and it totals 28 runs across them.
  - Property: **consistent**
  - Evidence, in `trials/run-it/REPORT.md`: "Three screens with no skill, one run per task, Claude Haiku with a shell."

## Nothing wrong

`RESEARCH.md`, `GLOSSARY.md`, `INBOX.md`, `BACKLOG.md`, `AGENTS.md`, `TRAIL.md`, `CRITERIA.md`, `trials/README.md`, `ops/audit/instruction.md`, `ops/code/instruction.md`, `ops/core/reproduce/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`
