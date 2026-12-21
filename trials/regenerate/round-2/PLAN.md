# Regenerate the audit from principles, round two: plan

Written before any run. Branch `test/regenerate-audit-2026-12-21`. Round one (`../PLAN.md`, `../RESULT.md`, `../copies/`) is a record and is not changed.

## The question

Round one's texts told the rebuilding model names, signatures and formats. Round two gives it principles instead.
Does a short text of principles, with no names, types or formats, lead a fresh model to an audit of the accepted shape?
Do examples of rejected code add to it?

## The arms

Three texts, used unchanged: `principles.md` (198 words), `failures.md` (128), `audit.md` (134).
- PRINCIPLES: `TASK.md` = principles.md, audit.md, closing paragraph. Copies PRINCIPLES-1..3.
- FAILURES: `TASK.md` = principles.md, failures.md, audit.md, closing paragraph. Copies FAILURES-1..3.

Closing paragraph, the same in both: "Write the Python of the operation in `ops/audit/`. Choose the files and names yourself. The two text files in that folder are given and must not be changed. You may read `core/`, `base/` and `infra/` to use them correctly, and you may not change them. Write complete files. When you are done, stop."

## Given and hidden

Each copy is a fresh `claude` (model `sonnet`, 60 turns, 20 minutes, tools Read, Glob, Grep, Write, Edit; no shell, no network), started by GitHub Actions in a clean folder that is not a git repository.
Given: `core/`, `base/`, `infra/`, `ops/__init__.py`, `ops/audit/instruction.md`, `ops/audit/report.md.j2`, `TASK.md`. Same as round one.
Hidden: the original audit code, every test, every document, the other operations, the history.
Because the copy chooses its files: in a checkout, every `*.py` in `ops/audit/` is deleted, then every `*.py` the copy wrote under `ops/audit/` is copied in.

## Measures

Per copy: files written with line counts; `run` pasted in full; whether `run` is assignments from one call each followed by an explicit `return execution.Succeeded(...)`; how an outside failure of the model call is handled; whether the report text is built by the template from a data shape or in Python; whether the operation does input or output outside core; mypy; passed and failed of `tests/test_layers.py`, `tests/integration/test_audit_in_sandbox.py`, `tests/ops/test_audit.py`; for each failed layer or end-to-end test, a one-line cause, sorted into "a name or exact text the task did not give" versus "a real difference in behaviour or structure"; whether the given text files, `core/`, `base/`, `infra/` were left unchanged.

## Limits

- Few copies (three per arm); one operation.
- The judge of how the code reads is the maintainer, not a test.
- The tests judge behaviour and shape only.

## Predictions, as given

The unit tests that import the audit's functions by name fail in 6 of 6, because no names are given; that is expected and is not a fault of the copies. The end-to-end tests fail in most copies on exact text (commit subject, formats) and pass on behaviour that the template fixes. `run` is a list of steps with an explicit return in at least 2 of 3 PRINCIPLES copies and 3 of 3 FAILURES copies. The layer tests pass in at least 2 of 3 in each arm. At least one PRINCIPLES copy puts everything in one or two files; no FAILURES copy does.

## Added 2026-12-21, after the first six copies (PRINCIPLES-1..3, FAILURES-1..3) had finished

A third arm, requested by the maintainer, to test the mix: principles evoked by key terms and names, plus specific failures each with its fix.
- FIXES: `TASK.md` = principles.md, `fixes.md` (222 words, unchanged, stored beside the other texts), audit.md, the same closing paragraph. Copies FIXES-1..3, same isolation and settings. Workflow `.github/workflows/regenerate-2-fixes.yml`, trigger `trials/regenerate/round-2/RUN-FIXES`. The results of the first six are left as they are.

Prediction for FIXES, written before its copies run: "With failures and their fixes: `run` is a list of steps with an explicit return in 3 of 3; the mechanics sit in modules beside the entry file in 3 of 3; an outside failure of the model call is raised as a fault in 3 of 3, against at most 2 of 3 in the FAILURES arm; the function that checks quotations is named `get_findings` in 3 of 3, because the text gives that name."
