# Audit

Run 18 Dec 2026, 19:37 ET on commit `eb21316` by one fresh copy of `sonnet` with read-only tools, from the instructions in `ops/audit/instruction.md`. Turns: 48. Cost: $0.6284. Findings: 3 verified, 0 unverified (quote not found in its file, left out below). Numbers checked: 78.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the stored JSON.

## `trials/README.md`

- The quota row says the invented items were rated 30 or less, but the quota report counts 35 second descriptions of planted bugs as made up, with a mean rating of 46.
  - Property: **consistent**
  - Evidence, in `trials/README.md`: "invented items rated 30 or less"

## `trials/prime/REPORT.md`

- This report FINDINGS.md cites still gives the truth as about 0.4 wrong of 10, though the own-tasks-reask correction lowered it to 0.16 and the report carries no correction note.
  - Property: **current**
  - Evidence, in `trials/prime/REPORT.md`: "Truth is about 0.4 wrong and 9.6 right of 10."

## `CRITERIA.md`

- CRITERIA.md says no fix has been tried on a second set of tasks, but FINDINGS.md and the quota report show the 'or none' way out tested on code bugs and table rows, a different set of tasks.
  - Property: **consistent**
  - Evidence, in `CRITERIA.md`: "No fix has been tried on a second set of tasks."

## Nothing wrong

`README.md`, `FINDINGS.md`, `RESEARCH.md`, `GLOSSARY.md`, `INBOX.md`, `BACKLOG.md`, `AGENTS.md`, `TRAIL.md`, `ops/audit/instruction.md`, `ops/change/instruction.md`, `ops/judge/instruction.md`, `ops/solve/instruction.md`
