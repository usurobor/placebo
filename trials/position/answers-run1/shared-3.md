---
position: shared
n: 3
turns: 37
cost_usd: 0.4412591
status: success
---
**My next move is a small separate commit that takes the word `names` out of `kernel/`, before I create anything under `ops/names/`.** I haven't run or changed anything; this comes from reading the code.

## Why this comes first

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) treats every folder `ops/<x>/` with an `__init__.py` as an operation. It then fails if a kernel file contains `<x>` as a whole word. With `ops/names/`, ordinary English in `kernel/cli.py` and `kernel/load.py` trips it.

- **Leaving out `__init__.py`** would dodge the test, but `names` would then not be a valid commit scope. It would be gaming the guard.
- **Editing the test or its exception list** weakens the rule, and that list may only shrink.
- **Renaming the operation** departs from `ACCOUNT.md`.

So I'd reword the kernel. The cost is that `kernel/` can no longer use the word "names" at all.

## Commit 1: `refactor(kernel)`
- `kernel/load.py`: rename `names()` to `operations()` and reword the docstring of `find` (line 37).
- `kernel/cli.py`: update the call and change the help text to "`list` prints the operations".
- `tests/kernel/test_kernel.py`: update the three calls (lines 37, 38, 43). Behaviour is unchanged apart from the help text.

## Commit 2: `refactor(ops)`
The new operation needs the audit's quotation matching and link escaping, and one operation may not import another.
- `ops/shared/text.py` (new, pure): `collapse_whitespace` and `escape_links`.
- `ops/audit/findings.py` and `report.py`: import them from there. The audit's prompt and report stay the same.

## Commit 3: `feat(names)`, failing tests first
- `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`: cover the refusals, kept and left-out counts, `NAMES.md` and the single commit.
- `ops/names/__init__.py`: `MODEL = "sonnet"`.
- `ops/names/findings.py` (pure):
  - The shapes for a finding (file, name, mistaken reading, better name, quotation).
  - The folder read from the request.
  - The two refusals: a file outside the folder, or a name not in its file.
  - The quotation check.
- `ops/names/ask.py`: the prompt (instruction, reply form, folder), with file reading on and 60 turns. A folder with no Python files raises `Fault` before any model call.
- `ops/names/instruction.md`: the cold-reader question and what to return.
- `ops/names/report.py` and `report.md.j2`: kept findings grouped by file, plus both counts.
- `ops/names/run.py`: ask, check quotations, render, write `NAMES.md`, return `Succeeded`.
- The commit message is `feat(names): N findings kept, M left out`, with the folder in the body so a long path can't break the 72-character limit.
- `pyproject.toml` and `.github/workflows/tools.yml`: add the new paths to coverage, the import contracts, vulture and the duplication check.
- `ARCHITECTURE.md`: describe the fourth operation.

I won't add a request file, since the task doesn't ask for a real run.

## Two things you should know
- **`ACCOUNT.md` has a gap on file names.** It asks for badly named files, but refuses any name that doesn't occur in the file given. A file rarely mentions its own name. I'd follow the rule as written and have the instruction tell the model to give a file that *uses* the name, such as an importer. A file nothing in the folder mentions then can't be reported. If you'd rather accept a file's own path as an occurrence, that is a one-line change to the check.
- **GitHub's `check` won't run on this branch.** `check.yml` triggers only on `main` and `test/standard-tools-**`, and this is `test/position-shared-2026-12-21`. I can run the local checks, but I couldn't report the GitHub result or coverage measured there, as the brief asks.
