# Audit

Run 20 Dec 2026, 01:24 ET on commit `f6e4dfe` by one fresh copy of `sonnet` with read-only tools, from the instructions in `ops/audit/instruction.md`. Turns: 78. Cost: $1.0885. Findings: 14 whose quotation was found in the file named, 0 left out because it was not.

Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.

## `BACKLOG.md`

- The row points at a section of ARCHITECTURE.md called "What is not unified", and ARCHITECTURE.md has no such section; its nearest section is "What is not done yet".
  - Property: **linked**
  - Evidence, in `BACKLOG.md`: "What is not unified"
- The row cites "known weak points" in ARCHITECTURE.md for the figure that five of six jobs ended larger. ARCHITECTURE.md has no such section and does not hold the figure.
  - Property: **linked**
  - Evidence, in `BACKLOG.md`: "five of six jobs told to end smaller ended larger"
- The row says the runner only asks through a form. trials/README.md and ops/trial/settings.py now give an arm a `form` of kind `text`, and the answer-form trial ran free text.
  - Property: **current**
  - Evidence, in `BACKLOG.md`: "The runner only asks through a form"

## `INBOX.md`

- The item sends the reader to the last section of ARCHITECTURE.md for the four-layer design. The last section is "What is not done yet"; the layers are described near the top.
  - Property: **linked**
  - Evidence, in `INBOX.md`: "ARCHITECTURE.md), last section"
- The item still presents the form-of-answer trial as unrun and as something that must go first. The answer-form trial has run, and FINDINGS.md reports its result.
  - Property: **current**
  - Evidence, in `INBOX.md`: "This goes before any new trial, since it tests the instrument."
- The item cites "patterns 2 and 3" in FINDINGS.md. The third was demoted to a lead, and FINDINGS.md now has two patterns.
  - Property: **current**
  - Evidence, in `INBOX.md`: "Related: patterns 2 and 3 in"
- The file gives the code size growth as about 2,300 to 3,700 lines over two days. BACKLOG.md gives about 1,100 to 5,150 in three days and CONVENTIONS.md says fivefold, with no word on why the counts differ.
  - Property: **consistent**
  - Evidence, in `INBOX.md`: "The code went from about 2,300 lines to about 3,700 over the same two days."

## `FINDINGS.md`

- The file calls the stopping-too-early result a lead for a "fourth" pattern, but the file holds two patterns plus one lead and says the third was demoted.
  - Property: **consistent**
  - Evidence, in `FINDINGS.md`: "It is a lead for a fourth pattern."
- The file dates the answer-form trial 20 December. Its run folder is 2026-12-19-1947 and trials/README.md says "Run, 19 Dec 2026".
  - Property: **consistent**
  - Evidence, in `FINDINGS.md`: "A trial on 20 December held the question still"

## `ARCHITECTURE.md`

- The file says eng is suspended, but .github/workflows/eng.yml still runs it on every push to request/**, and the BACKLOG rows treat eng as live.
  - Property: **consistent**
  - Evidence, in `ARCHITECTURE.md`: "Suspended since 20 December"
- The file says the three kernel files that name an operation read trial.yaml. Only kernel/commit/read.py does; kernel/push/pure.py does not.
  - Property: **checked**
  - Evidence, in `ARCHITECTURE.md`: "They read `trial.yaml` to know which trials exist."

## `trials/README.md`

- The file says the push rule refuses any change to a committed run folder. kernel/push/pure.py allows adding files and changing RESULTS.md and charts.
  - Property: **checked**
  - Evidence, in `trials/README.md`: "refuses any change to a committed run folder"

## `CONVENTIONS.md`

- The file says test_every_module_is_one_kind checks kernel/hooks/pre-push. The test walks only *.py files under CODE_DIRS plus tools/push.py, so the shell hook is not checked.
  - Property: **checked**
  - Evidence, in `CONVENTIONS.md`: "`tools/push.py` and `kernel/hooks/pre-push`"

## `trials/own-tasks-free/REPORT.md`

- The report refers to "the three forecast errors in FINDINGS", but FINDINGS.md now has two patterns and one lead.
  - Property: **current**
  - Evidence, in `trials/own-tasks-free/REPORT.md`: "the first of the three forecast errors"

## Nothing wrong

`README.md`, `GLOSSARY.md`, `CRITERIA.md`, `RESEARCH.md`, `TRAIL.md`, `ops/audit/instruction.md`, `ops/eng/code/instruction.md`, `ops/eng/design/instruction.md`, `ops/eng/test/instruction.md`, `ops/trial/interpret/instruction.md`, `ops/trial/judge/instruction.md`, `ops/trial/solve/instruction.md`
