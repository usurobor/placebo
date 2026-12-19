# Audit

Run 19 Dec 2026, 14:22 ET on commit `cf164b4` by one fresh copy of `sonnet` with read-only tools, from the instructions in `ops/audit/instruction.md`. Turns: 48. Cost: $0.6939. Findings: 7 verified, 0 unverified (quote not found in its file, left out below).

Each run replaces this file; earlier audits are in its history. This file is written by a script from the stored JSON.

## `RESEARCH.md`

- Step 9 says FINDINGS.md holds three failures, but FINDINGS.md lists two patterns and a lead that it says is not yet a pattern.
  - Property: **consistent**
  - Evidence, in `RESEARCH.md`: "[FINDINGS.md](FINDINGS.md) holds the three failures."

## `INBOX.md`

- An inbox item calls the error-it-can-name result "the third pattern in FINDINGS.md", but FINDINGS.md demoted it to a lead after an audit.
  - Property: **consistent**
  - Evidence, in `INBOX.md`: "This looks like the third pattern in [FINDINGS.md](FINDINGS.md)"
- The same code growth is stated as "more than a third" in one item and as about 2,300 to about 3,700 lines (roughly 60%) in another.
  - Property: **consistent**
  - Evidence, in `INBOX.md`: "the same work also grew the code by more than a third"

## `BACKLOG.md`

- The backlog item speaks of "the three patterns", but FINDINGS.md and README.md hold two patterns and one lead.
  - Property: **consistent**
  - Evidence, in `BACKLOG.md`: "Run the trials that carry the three patterns again through"

## `trials/README.md`

- The README says the push rule refuses any change to a committed run folder, but the rule lets RESULTS.md and *.svg files be modified.
  - Property: **measured**
  - Evidence, in `trials/README.md`: "a push rule refuses any change to a committed run folder"

## `trials/own-tasks-free/REPORT.md`

- The report refers to "the three forecast errors in FINDINGS", but FINDINGS.md has no such list: it has two patterns and a lead.
  - Property: **current**
  - Evidence, in `trials/own-tasks-free/REPORT.md`: "This is the first of the three forecast errors in [FINDINGS](../../FINDINGS.md) seen from the other side."

## `trials/prime/REPORT.md`

- After the report's own correction that puts the truth at about 0.16, point 6 still compares the best arm with the superseded truth of about 0.4.
  - Property: **current**
  - Evidence, in `trials/prime/REPORT.md`: "2.45 wrong against about 0.4"

## Nothing wrong

`README.md`, `FINDINGS.md`, `CRITERIA.md`, `GLOSSARY.md`, `AGENTS.md`, `TRAIL.md`, `ops/audit/instruction.md`, `ops/eng/code/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/test/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`, `trials/forecast-record/REPORT.md`, `trials/forecast-cells/REPORT.md`, `trials/forecast-articulate/REPORT.md`, `trials/forecast-sweep/REPORT.md`, `trials/own-tasks-reask/REPORT.md`, `trials/key-errors/REPORT.md`, `trials/quota/REPORT.md`, `trials/one-loop/REPORT-v2.md`, `trials/own-cases/README.md`
