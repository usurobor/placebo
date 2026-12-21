---
position: words
n: 2
turns: 29
cost_usd: 0.3545019
status: success
---
**My next move is a small preparatory commit in `kernel/`, before creating anything under `ops/names/`.** As written, the repository's own tests would reject the new operation. I got this from reading the code; I haven't run any tests.

## Two blockers

1. **The operation's name trips a kernel guard.** `test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) treats every `ops/*/__init__.py` folder as an operation and searches `kernel/` for that word. `names` is already there, as ordinary English and as a function name (`kernel/cli.py:16` and `:24`, `kernel/load.py:13`).
2. **The documented place for shared code is closed.** `ARCHITECTURE.md:24` says code two operations need goes in `ops/shared/`. The new operation needs the audit's quotation check, but the import test (`tests/test_layers.py:170`) refuses any `ops.shared` import.

## Order of work

**Commit 1: free the word, with no change in behaviour**
- `kernel/load.py`: rename `names()` to `operations()`.
- `kernel/cli.py`: call `load.operations`, and reword the help to "`list` shows the operations…".
- `tests/kernel/test_kernel.py`: follow the rename.

This satisfies the guard without weakening it. The cost is that kernel text can't use the word "names" from then on. If you'd rather not accept that, the alternative is to call the operation something else.

**Commit 2: open `ops/shared/`**
- `tests/test_layers.py`: first a failing case, then allow `ops.shared` imports.
- `ops/shared/__init__.py` and `ops/shared/quotes.py`: move `collapse_whitespace`, the quotation lookup and `escape_links` there.
- `ops/audit/findings.py` and `report.py`: import them. The audit's prompt and report stay the same.

**Commit 3: the operation, tests first**
- `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`.
- In `ops/names/`:
  - `__init__.py`: the model, `sonnet`.
  - `findings.py`: the reply's form, the refusals and the quotation check.
  - `ask.py`: the prompt with the folder's Python files listed, read access and 60 turns.
  - `report.py`: the data for `NAMES.md` and the commit message.
  - `run.py`: only the steps.
  - `instruction.md` and `report.md.j2`.
- `pyproject.toml`: import contracts, coverage and vulture paths.
- `.github/workflows/tools.yml`: the duplicate-code path.
- `ARCHITECTURE.md`: add the fourth operation.

I would add no request file, since that asks for a real run.

## How I'd read the account

- **`file`** is the file containing the quoted line, not necessarily where the name is defined. This matters for badly named files: a file's name usually appears only where another file imports it. One that nothing in the folder mentions can't be reported.
- **"Occurs"** means as a whole word, so `run` doesn't match inside `runner`.
- **The folder** includes its subfolders. A folder with no Python files stops the run before any model call.
- **The commit** is `audit(names): N findings, M left out`. No commit type fits exactly, and this avoids adding one to `core`.

None of these needs to hold up the work. I'd list them in the final report so you can overrule any of them.
