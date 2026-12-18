# Audit

Run 18 Dec 2026, 18:37 ET on commit `9844b7f` by one fresh copy of `sonnet` with read-only tools, from the instructions in `ops/audit/instruction.md`. Turns: 36. Cost: $0.4309. Findings: 2 verified, 0 unverified (quote not found in its file, left out below). Numbers checked: 75.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the stored JSON.

## `BACKLOG.md`

- BACKLOG lists as not yet done the JSON-validated audit with generated AUDIT.md and Trail lines, but ops/audit (schema.cue, verify.py, render.py) run by tools/step.py already does exactly that.
  - Property: **current**
  - Evidence, in `BACKLOG.md`: "Have the auditor return its findings as JSON in one fixed shape"

## `TRAIL.md`

- The pinned row says nothing yet got this right and points to BACKLOG, but ops/audit/render.py now generates the Trail lines from validated JSON, so the row's 'Got right here' cell is out of date.
  - Property: **current**
  - Evidence, in `TRAIL.md`: "None yet; see BACKLOG"

## Nothing wrong

`README.md`, `FINDINGS.md`, `CRITERIA.md`, `RESEARCH.md`, `GLOSSARY.md`, `INBOX.md`, `AGENTS.md`, `trials/README.md`
