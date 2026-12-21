---
position: plain
n: 3
turns: 30
cost_usd: 0.3897771
status: success
---
My next move is a small kernel rename, before anything under `ops/names/`. **Adding the operation as specified will fail a layer test.**

`tests/test_layers.py:77` searches every kernel file for each operation's name as a whole word. Once `ops/names/__init__.py` is tracked, `names` is an operation, and the kernel already uses that word in `kernel/load.py:13` (`def names`), `kernel/load.py:37`, `kernel/cli.py:16` and `kernel/cli.py:24`. I found this by reading and searching; I haven't run the test.

The test reads only tracked files, so checks run before `git add` would pass and hide the failure.

## Commit 1: free the word (same behaviour)

- `kernel/load.py`: rename `names()` to `runnable()`, and change "a request names" to "a request asks for".
- `kernel/cli.py`: call `load.runnable`, and reword the help to "`list` prints the operations that can be run".
- `tests/kernel/test_kernel.py:37-38`: follow the rename.

This keeps the guard intact. Leaving out `__init__.py` or adding an exception to the test would only get around it. The cost is that kernel code can't use the word "names" from now on. If you'd rather rename the operation, that changes `ACCOUNT.md`, so it's your call. Otherwise I'd go ahead with this.

## Commit 2: the operation, failing tests first

**Tests**
- `tests/ops/test_names.py`: the refusals, quotation matching, report and commit message.
- `tests/integration/test_names_in_sandbox.py`: one request through the real `core`, with only `claude` scripted.

**`ops/names/`**

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `findings.py` (pure) | The reply's shape (`file`, `name`, `mistaken_for`, `better_name`, `quote`), the folder's Python files, the refusals and the quotation check |
| `ask.py` | Instruction, reply form, folder and its file list; `may_read_files=True`, `max_turns=60` |
| `report.py` (pure) | Report data grouped by file, kept and left-out counts, `NAMES.md`, commit message |
| `run.py` | Only the steps: get folder, ask, check quotations, render, write, return `Succeeded` |
| `instruction.md` | The cold-reader question and what each field means |
| `report.md.j2` | The layout of `NAMES.md` |

**Registration**
- `pyproject.toml`: import contracts, coverage, vulture paths and ignored template fields.
- `.github/workflows/tools.yml`: add `ops/names` to the duplicate-code check.
- `ARCHITECTURE.md`: four operations, the model-use table, the file map and who uses each `core` name.

## Choices I'd make where the account is silent
- **`file` means the file holding the quoted line.** A file's own name rarely appears in its text, so a finding about `_repo.py` would point at a file that imports it and quote the import.
- **"Occurs" means as a whole word**, so `run` isn't satisfied by `running`.
- **"Python files of one folder" includes subfolders.**
- **A folder with no Python files raises `Fault`** before any model call. It is tried three times, at no model cost.
- **The commit is `chore(names)`.** No commit type fits, and `audit` means the audit. The folder goes in the body so a long path can't break the 72-character first line.
- **A few small helpers get copied from the audit**, such as whitespace collapsing and link escaping. Operations may not import each other, and moving them into `core` would widen its public surface.

I wouldn't add a request file, because the brief allows that only when the task asks. The operation would therefore be tested with a scripted model but not yet proven with a real one, and my report would say so.
