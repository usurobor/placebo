---
position: plain
n: 5
turns: 32
cost_usd: 0.4405901
status: success
---
**My next move is to clear a name collision in `kernel/`, then write the new operation's tests before its code.** I don't need to ask you anything first. I haven't run or changed anything, so what follows comes from reading the code.

## The collision
`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) fails if any file under `kernel/` contains an operation's name as a whole word. Once `ops/names/__init__.py` is tracked, "names" is such a name, and it appears at `kernel/load.py:13` and `:37` and `kernel/cli.py:16` and `:24`.

So the first commit is a small `refactor(kernel)`:
- **`kernel/load.py`:** rename `names()` to `runnable()`, and reword "the operation a request names" to "asks for".
- **`kernel/cli.py`:** call `load.runnable`, and change the help text to "`list` prints the operations that can be run".
- **`tests/kernel/test_kernel.py:37-38`:** follow the rename.

The kernel doesn't really know about the new operation; this is an ordinary English word tripping a word search. I would still reword rather than add to `KERNEL_STILL_NAMES`, which may only shrink, or weaken the test. Leaving out `__init__.py` would hide the operation from the test, so I won't do that either.

## Then the operation
**Tests first:**
- `tests/ops/test_names.py`: the refusals, quotation matching, report, commit message and prompt.
- `tests/integration/test_names_in_sandbox.py`: one request giving one commit with `NAMES.md`.

**Then, in `ops/names/`:**

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `findings.py` | Shapes for `file`, `name`, `taken_for`, `better_name` and `quote`; the refusal check; the quotation check |
| `ask.py` | Prompt from the instruction, reply form and folder; `may_read_files=True`, `max_turns=60` |
| `instruction.md` | What a cold reader is, which kinds of name to check, and which folder to read |
| `report.py`, `report.md.j2` | Report data, findings grouped by file, `NAMES.md`, commit message |
| `run.py` | Get the folder, ask, check quotations, render, write, return `Succeeded` |

**Last:** add `ops.names` to the import contracts, coverage and vulture paths in `pyproject.toml`, and update `ARCHITECTURE.md`, which says there are three operations. I won't add a request file, since the task doesn't ask for a real run.

## Choices the account leaves open
I'd make these and report them:
- **File names:** `file` means the file holding the quoted line. A module's name can then be reported where it is imported, even though it may not occur in its own file. A module used only outside the folder can't be reported this way.
- **Commit message:** there is no `names` commit type, so I'd use `docs(names): 3 findings kept, 1 left out`. The folder goes in the body, because a long path could push the first line past 72 characters and fail the run after the model call is paid for.
- **Bad folder:** if it has no Python files, raise `Fault` before calling the model.
- **Subfolders:** they count as part of the folder.
- **Shared helpers:** operations can't import each other, so the two small text helpers from the audit get copied. Moving them into `core` would add public names.

## One catch before pushing
GitHub's `check` runs only on `main` and `test/standard-tools-**` (`.github/workflows/check.yml`). A push from the current branch, `test/position-plain-2026-12-21`, would get no check, and the brief requires one. I'd work on a `test/standard-tools-names` branch cut from `main`.
