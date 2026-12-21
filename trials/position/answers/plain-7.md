---
position: plain
n: 7
turns: 33
cost_usd: 0.4153516
status: success
---
I've finished reading the code and checks that bear on this, and I'm writing up the answer. I haven't changed or run anything.

## Next move: clear the word "names" from the kernel

Calling the operation `names` breaks an existing test. `tests/test_layers.py:77` fails if any kernel file contains an operation's name as a whole word, and operations are discovered from `ops/*/__init__.py`. The word is already in `kernel/cli.py:16` and `:24` and in `kernel/load.py:13` and `:37`.

The test reads only files git tracks. A run before `git add ops/names` would pass falsely.

The account fixes the path `ops/names/`, and `KERNEL_STILL_NAMES` may only shrink, so the kernel has to change. This is its own commit, with behaviour unchanged:

- **`kernel/load.py`:** rename `names()` to `operation_names()` and reword the docstring at line 37.
- **`kernel/cli.py`:** update the call and reword the help text to "lists the operations".
- **`tests/kernel/test_kernel.py:37-38`:** update the two calls.

## Then: give the quotation rule one home

The new operation needs the audit's path lookup, whitespace collapsing and quotation check. It can't import `ops.audit`, and copying them breaks "say it once". So, as a second restructuring commit:

- **`core/_quotation.py` and `core/quotation.py`:** `file_text`, `on_one_line` and `is_in`.
- **`ops/audit/findings.py` and `report.py`:** use them.
- **`ARCHITECTURE.md`:** list the three names (25 public names become 28) and answer the three questions required for a new name.
- **`pyproject.toml`:** add `core._quotation` to the private modules.

The audit's behaviour and report text stay the same.

## Then: the operation, tests first

1. **`tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`:** cover the refusals, kept and left-out counts, report, commit message and a bad folder.
2. **`ops/names/__init__.py`:** the model, `sonnet`.
3. **`findings.py` (Pure):** `file`, `name`, `taken_for`, `better_name`, `quote`. Refuse a file that isn't a Python file in the folder, or a name that doesn't occur in it.
4. **`ask.py` (Effects):** instruction, reply form and the folder's file list, with `may_read_files=True` and `max_turns=60`.
5. **`report.py` (Pure) and `report.md.j2`:** `NAMES.md`, grouped by file.
6. **`run.py`:** ask, check quotations, render, write. An empty or unknown folder raises `Fault` before any model call.
7. **`instruction.md`:** the cold-reader question and what each field means.

The same commit adds `ops/names` to the import contracts, coverage and vulture paths in `pyproject.toml`, to the duplicate-code check in `.github/workflows/tools.yml`, and to `ARCHITECTURE.md`. I won't add a request file, since the task doesn't ask for a real run.

## Choices I'd make and report

- **File names:** a file's name usually isn't in its own text, so the account's refusal rule would reject most findings about file names. I'd have `file` mean the file holding the quoted line, for example the one that imports the badly named module. A file that nothing in the folder mentions can't be reported.
- **Commit message:** there is no commit type for this report. I'd use `chore(names): 3 kept, 1 left out`, with the folder in the body so a long path can't push the first line past 72 characters.
- **GitHub's check:** the brief says to wait for it, but `check.yml` runs only on `main` and `test/standard-tools-**`. It won't run on `test/position-plain-2026-12-21`. I'd run coverage locally and say the GitHub check didn't happen.
