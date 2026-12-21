---
position: shared
n: 6
turns: 30
cost_usd: 0.38093030000000005
status: success
---
My next move is a small commit in `kernel/`, made before any file of the operation exists, because adding `ops/names/` as it stands would turn a test red.

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) searches every kernel file for each operation's folder name as a whole word. This operation is called `names`, and `kernel/load.py` and `kernel/cli.py` both use that English word. The test will fail as soon as `ops/names/__init__.py` is tracked.

## Commit 1: free the word `names` in the kernel
- `kernel/load.py`: rename `names()` to `operations()`, and reword "the operation a request names" (line 37) to "the operation named in a request".
- `kernel/cli.py`: call `load.operations`, and reword the `list` help text (line 16).
- `tests/kernel/test_kernel.py`: update the call at line 43.

I wouldn't add these files to `KERNEL_STILL_NAMES`, which may only shrink. The catch is that no kernel file will be able to use the word "names" afterwards. The lasting fix is a sharper test or a different operation name. I'd keep the name you gave and report this.

## Commit 2: share what both operations need
The new operation needs the audit's quotation and path checks, and one operation may not import another.
- New `ops/shared/quotations.py` (`Pure:`): `file_text`, `collapse_whitespace`, the quotation check (taking a path and a quotation, not an audit `Finding`) and `escape_links`.
- `ops/audit/findings.py`, `ops/audit/report.py`, `tests/ops/test_audit.py`: use the shared module, with no change in behaviour.
- `pyproject.toml`: add `ops/shared/*` to coverage and vulture, so the moved code stays checked.

## Commit 3: the operation, failing tests first
- `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`: the prompt, both refusals, kept and left-out counts, the report, the single commit, and a folder with no Python files.

Then in `ops/names/`:

| File | What goes in it |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `findings.py` | The reply's shape (file, name, taken for, better name, quotation), the folder read from the request, the refusals and the quotation check |
| `ask.py` | The instruction, reply form, folder and its `.py` files; `may_read_files=True`, `max_turns=60` |
| `report.py` | Data for `NAMES.md`, grouped by file, and the commit message with kept and left-out counts |
| `run.py` | Ask, check quotations, render, write, return `Succeeded`; a `Fault` if there is no reply or nothing to read |
| `instruction.md` | The cold-reader question, and how to fill each field |
| `report.md.j2` | The counts, then findings by file |

Also `pyproject.toml` (coverage, vulture, import contracts), `.github/workflows/tools.yml` (lint paths) and `ARCHITECTURE.md` (the fourth operation).

## Choices where `ACCOUNT.md` leaves room
- **Which file a finding gives:** the one holding the quoted use, which may not be where the name is defined. A file name is written as it appears there (`findings`, not `findings.py`), otherwise it could rarely pass the "name occurs in the file" check.
- **What "occurs" means:** a whole-word match, so a short name doesn't pass by sitting inside a longer one.
- **Commit type:** `feat(names)`. There is no `names` type, and adding one would change `core`.

## A problem at the end
The brief says to wait for GitHub's `check`, but `check.yml` runs only on `main` and `test/standard-tools-**`. A push of the current branch, `test/position-shared-2026-12-21`, won't start it, so coverage wouldn't be measured. When I get there, I'd run the local checks and tell you the GitHub check is missing, unless you want the work on a branch that triggers it.

I haven't changed any files or run any tests; the test failure above comes from reading the test and searching `kernel/`.
