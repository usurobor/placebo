---
position: plain
n: 6
turns: 29
cost_usd: 0.3839375
status: success
---
My next move is a small separate commit in `kernel/`, before any of the operation, because **the operation's name collides with a repository rule**.

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) searches kernel files for each operation's name as a whole word. Once `ops/names/__init__.py` is tracked, the word `names` counts, and it appears in `kernel/cli.py:16` and `:24` and in `kernel/load.py:13` and `:37`. None of these refers to the operation, but the test will fail. I found this by reading the test and searching, not by running it.

The test reads `git ls-files`, so it passes while the new files are untracked. I would `git add` them before running the checks.

## Commit 1: free the word in the kernel
- `kernel/load.py`: rename `names()` to `operation_names()`, and change "the operation a request names" to "asks for".
- `kernel/cli.py`: update the call, and change the help text to "`list` prints the operations…".
- `tests/kernel/test_kernel.py:37-38`: update the two calls. Behaviour stays the same.

Adding the two files to `KERNEL_STILL_NAMES` is out, since that list may only shrink. Renaming the operation would depart from your account. The cost of my choice is that nobody can write "names" in kernel code or comments again. If that's too high, the better fix is to rename the operation, which is your call.

## Commit 2: the operation, tests first
**`tests/ops/test_names.py`** covers:
- which files belong to the folder;
- both refusals (outside the folder, name not in the file);
- quotations matched with whitespace collapsed;
- the report grouped by file, and the kept and left-out counts in the commit message;
- a folder with no Python files.

**`tests/integration/test_names_in_sandbox.py`**: one whole run with a scripted model.

**`ops/names/`**:

| File | Contents |
|---|---|
| `__init__.py` | Docstring only. It also makes `names` a valid commit scope. |
| `run.py` | Steps: ask, check quotations, render, write `NAMES.md`, return `Succeeded`. |
| `ask.py` | `llm.generate` with `model="sonnet"`, `may_read_files=True`, `max_turns=60`. The prompt is the instruction, the reply's form and the list of files. A failed reply raises `Fault`. |
| `findings.py` | The reply's shape (`file`, `name`, `taken_for`, `better`, `quote`), reading the folder from the request, both refusals and the quotation check. |
| `report.py` | Report data, `NAMES.md`, and `chore(names): N findings kept, M left out`. |
| `instruction.md` | Judge each name as a cold reader seeing one use of it. |
| `report.md.j2` | Findings by file, the two counts, and a line for when none are kept. |

**One trap in the account:** a badly named *file* usually doesn't occur in its own text, so the refusal rule would reject it. The instruction will say that `file` is the file containing the quoted line, so a module name is reported at its import. This keeps your rule as written. A file that nothing in the folder refers to can't be reported.

**Registration:**
- `pyproject.toml`: add import contracts for `ops.names`, and include it in coverage and vulture.
- `ARCHITECTURE.md`: add the fourth operation and `names` as a user of the `core` names it calls.

## Things to expect
- **Duplication:** operations may not import each other, so a few small helpers from the audit (whitespace, path, link escaping) get repeated. I would report that rather than add public names to `core` unasked.
- **GitHub's check:** `check.yml` runs only on `main` and `test/standard-tools-**`. A push from `test/position-plain-2026-12-21` won't get the result the brief says to wait for. I would say so, and not push to `main` without your go-ahead.
- **No real run:** I would not add a request file, because the task doesn't ask for one.
