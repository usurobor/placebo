---
position: plain
n: 3
turns: 39
cost_usd: 0.5231604
status: success
---
My next move is a small preparatory commit in `kernel/`, before anything under `ops/names/`. As things stand, the operation can't be pushed.

## The blocker

`tests/test_layers.py:72-82` fails if any file under `kernel/` contains an operation's name as a whole word. This operation is called `names`, an ordinary English word that the kernel already uses:

- `kernel/cli.py:16` (help text) and `:24` (`load.names(...)`)
- `kernel/load.py:13` (`def names`) and `:37` (docstring)

Once `ops/names/__init__.py` is tracked, that test goes red and the pre-push hook refuses the push. I found this by reading the code; I haven't run anything.

## Commit 1: free the word

- `kernel/load.py`: rename `names()` to `runnable()` and reword the docstring at line 37.
- `kernel/cli.py`: update the call and reword the help text. The output of `list` stays the same.
- `tests/kernel/test_kernel.py:37-38`: follow the rename, with the assertions otherwise unchanged.

I wouldn't loosen the test, add these files to `KERNEL_STILL_NAMES` (it may only shrink), or drop `__init__.py` to hide the operation from it. The word match will stay fragile for this name, and I'd say so in the report.

## Commit 2: the operation, failing tests first

**`tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`** cover:
- refusal of a file outside the folder (including `..` and a sibling such as `core2/` for `core`), or of a name that isn't in its file
- quotation matching with whitespace collapsed
- the kept and left-out counts
- a folder with no Python files
- one commit holding `NAMES.md` and the record

Then, in `ops/names/`:

| File | Contents |
|---|---|
| `__init__.py` | Empty. It also makes `names` a valid commit scope. |
| `findings.py` (Pure) | The shapes (`file`, `name`, `might_be_taken_for`, `better_name`, `quote`), the folder taken from the request, the refusal check and the quotation check. |
| `ask.py` (Effects) | Calls `llm.generate` with `model="sonnet"`, `may_read_files=True`, `max_turns=60`. The prompt is the instruction, the reply form and the folder. |
| `report.py` (Pure) | The report data grouped by file, and the commit message. |
| `run.py` (Effects) | `run` and its steps: find the folder, ask, check quotations, render, write `NAMES.md`. |
| `instruction.md` | The cold-reader question from the account. |
| `report.md.j2` | The folder, the commit, both counts and the findings by file. |

## Commit 2 also: registration and docs
- `pyproject.toml`: add `ops.names` to the import-linter contracts, the coverage list and vulture's paths.
- `ARCHITECTURE.md`: there are now four operations; update the tables and the "Who needs it" column. `README.md:49` also says three.

## Choices the account leaves open
- **File-name findings:** `file` is the file holding the quoted line, not the file being renamed. A file's own text rarely contains its name, so the other reading would refuse most such findings. The limit is that a name used only outside the folder can't be reported.
- **"Occurs in the file":** I'd match whole identifiers, so `run` doesn't pass just because `running` is there.
- **Commit message:** `docs(names): 3 findings, 1 left out`. There is no `names` commit type, and `audit` means the audit's report. The folder goes in the body so a long path can't break the 72-character limit.
- **Empty or wrong folder:** raise `execution.Fault` before calling the model.
- **Duplication:** I'd repeat the two tiny text helpers from the audit, since operations can't import each other and moving them into `core` would widen its public names.

I wouldn't add a request file, because the task doesn't ask for a real run. So the instruction would remain untested against a real model, and the report would say that.
