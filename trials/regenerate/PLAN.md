# Regenerate the audit from two short texts: plan

Written before any run. Branch `test/regenerate-audit-2026-12-21`.

## The question

Two short texts were written from the audit operation (`ops/audit/`): `general.md` ("How to write an operation", 334 words) and `audit.md` ("The audit", 448 words).
Can a fresh model that has never seen the audit's code, given only those texts, the audit's two shipped text files and read access to the packages it must call, write the audit's five Python files again so that the repository's own tests accept them?
And how much does the general text add over the specific one alone?

## The two arms

- BOTH: the general text, then the audit text. Three copies: BOTH-1, BOTH-2, BOTH-3.
- SPECIFIC ONLY: the audit text alone. Two copies: SPECIFIC-1, SPECIFIC-2.

## What each copy is given, and what is hidden

Each copy is a fresh `claude` (model `sonnet`, a turn limit of 60, a time limit of 20 minutes), started by GitHub Actions in a clean folder that is not a git repository.
It may read, search and write files there. It has no shell and no network tools.

Given:
- `core/`, `base/` and `infra/` as source, to read and not to change.
- `ops/__init__.py`, `ops/audit/instruction.md` and `ops/audit/report.md.j2` (the audit's two shipped text files, not to be changed).
- `TASK.md`: the text or texts of its arm, then a closing paragraph, the same in both arms: "Write the Python files of the operation in `ops/audit/`: `__init__.py`, `run.py`, `ask.py`, `findings.py`, `report.py`. The two text files in that folder are given and must not be changed. You may read `core/`, `base/` and `infra/` to use them correctly, and you may not change them. Write complete files. When you are done, stop."

Hidden: the original five audit files, every test, every document, the other operations (`ops/eng`, `ops/trial`), `legacy/`, `kernel/`, `runs/`, `trials/`, the git history.

After the copy stops, its five files replace the originals in a checkout of the branch (a file it did not write is removed, so that the original cannot stand in for it) and the repository's checks run on them.

## What is measured

Per copy:
- which of the five files exist;
- the body of `run`, pasted exactly, and whether it is the original's five steps (`ask_the_model`, `get_findings`, `render_report`, `update_audit_file`, then `return execution.Succeeded(message=commit_message(findings))`), a list of steps under other names, or neither;
- `python3 -m mypy` (strict): clean, or the number of errors;
- passed and failed counts of `tests/test_layers.py` (layer and shape rules), `tests/integration/test_audit_in_sandbox.py` and `tests/ops/test_audit.py` (the end-to-end behaviour of the audit, and the unit tests that import its functions by name), and the whole `tests` folder;
- total lines of the five files against the original's 210;
- the three most telling differences from the original.

## Limits

- One operation, and few copies: five runs cannot separate a small effect from luck.
- The texts were written by a model that could see the code, so they may carry what the code says more directly than a text written first would.
- The tests judge behaviour and shape. They do not judge whether the code reads well.
- The unit tests import functions by the original's names, so a copy that is right under other names still fails them.

## Predictions, as given

With both texts: `run` is the same five steps in 3 of 3 copies; the layer and shape tests pass in 2 of 3; the end-to-end behaviour tests of the audit pass in at least 1 of 3; the unit tests that import the audit's functions by name pass completely in at most 1 of 3; mypy is clean in 2 of 3.
With the audit text alone: `run` is a list of steps in at most 1 of 2, and the layer and shape tests pass in at most 1 of 2.
