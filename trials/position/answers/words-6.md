---
position: words
n: 6
turns: 27
cost_usd: 0.3707414
status: success
---
My next move is a small preparatory commit in `kernel/`, before anything under `ops/names/`, because **the name "names" trips a layer test.**

I only read files and ran nothing, so the test results below are predictions from the code.

**Why it comes first**

- `tests/test_layers.py` counts every `ops/*/__init__.py` as an operation. It then fails any kernel file containing that operation's name as a whole word.
- `kernel/cli.py:16` says "`list` names the operations", and `kernel/load.py` has `def names(` (line 13) and "a request names" (line 37).
- So adding `ops/names/__init__.py` would turn the suite red, although none of those lines refers to the operation.

I'd reword those lines rather than leave out `__init__.py` to dodge the test, or add to `KERNEL_STILL_NAMES`, which may only shrink.

**Commit 1, `refactor(kernel)`: free the word**
- `kernel/load.py`: rename `names()` to `loadable()` and reword the docstring at line 37.
- `kernel/cli.py`: update the call and the help text to "`list` prints the operations…". Its output stays the same.
- Any test that calls `load.names` follows the rename.

**Commit 2, `refactor`: create `ops/shared/`**

`ARCHITECTURE.md` says code that two operations need goes there, and one operation may not import another.
- `ops/shared/__init__.py` and `ops/shared/quotes.py`: `file_text`, `collapse_whitespace` and the quotation lookup, moved from `ops/audit/findings.py`.
- `ops/shared/shown.py`: `escape_links`, `turns_shown` and `cost_shown`, moved from `ops/audit/report.py`.
- `tests/test_layers.py`: it currently refuses `from ops.shared import …`. Allow it, and require every shared module to be pure.

The audit's prompt, report and commit message stay the same.

**Commit 3, `feat(names)`: the operation, tests first**
1. `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`, failing. They cover:
   - refusal of a file outside the folder, or of a name that isn't in its file;
   - quotations matched with whitespace collapsed;
   - the kept and left-out counts in `NAMES.md` and the commit message.
2. `ops/names/`:
   - `__init__.py`: `MODEL = "sonnet"`.
   - `findings.py` (pure): the reply shape (`file`, `name`, `taken_for`, `better_name`, `quote`), reading the folder from the request, and the refusal check.
   - `ask.py`: the instruction, reply form and file list, with `may_read_files=True` and `max_turns=60`.
   - `report.py` (pure): the report data, grouped by file, and the commit message.
   - `run.py`: ask, check quotations, render, write `NAMES.md`, return. A failed model call raises `Fault`.
   - `instruction.md` and `report.md.j2`.
3. Gates and docs: add `ops/names` and `ops/shared` to coverage, vulture and the import contracts in `pyproject.toml`, and to the duplicate-code check in `.github/workflows/tools.yml`. Add the operation to `ARCHITECTURE.md`.

**Choices I'd make and report**
- **File-name findings:** the account conflicts with itself here. A file's name need not appear in its own text, and the line that uses it is usually an import in another file. I'd accept the file's stem as occurring, but still look for the quotation in the finding's own file, as written. Most file-name findings would then be left out. If you want them kept, the fix is a `quote_file` field like the audit's.
- **Commit type:** `audit(names): …`, since there is no better existing type and adding one means changing `core`.
- **Folder:** include Python files in subfolders. A folder with none raises `Fault` before any model call.

I wouldn't add a request file, because the task doesn't ask for a real run. The operation would therefore be tested only against a scripted model, and I'd report it as unproven in real use.
