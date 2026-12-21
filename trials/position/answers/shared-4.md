---
position: shared
n: 4
turns: 31
cost_usd: 0.4487467
status: success
---
**My next move is a small commit to the kernel, before anything under `ops/names/`.** Adding the operation as described would turn an existing test red.

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) treats every folder under `ops/` with an `__init__.py` as an operation. It then fails any kernel file containing that folder's name as a whole word. Once `ops/names/__init__.py` exists, the word is "names", and `kernel/cli.py:16,24` and `kernel/load.py:13,37` already use it as ordinary English or as a function name. I found this by reading the test and searching the code; I haven't run anything.

## Commit 1: the kernel stops using the word

- **`kernel/load.py`:** rename `names()` to `operations()`, and reword the docstring at line 37 ("the operation a request asks for").
- **`kernel/cli.py`:** call `load.operations`, and change the help text to "`list` prints the operations".
- **`tests/kernel/test_kernel.py`:** update the calls at lines 37, 38 and 43, and the test name at line 36.

Behaviour stays the same. I wouldn't add the files to `KERNEL_STILL_NAMES`, which may only shrink, or loosen the test. The catch is that "names" is a common word, so this test will trip on it again. If you'd rather call the operation something like `naming`, that avoids it, but it departs from `ACCOUNT.md`, so I'd keep `names` unless you say otherwise.

## Then

**Commit 2: share what both operations need.** Move whitespace collapsing, safe file lookup, quotation matching, link escaping and the "unknown" formatting of turns and cost from `ops/audit/` into `ops/shared/`. Copying them would break "say it once" and likely trip the duplicate-code check. The audit's prompt and report stay the same.

**Commit 3: the operation, tests first.** I'd write `tests/ops/test_names.py` and a sandbox run, see them fail, then add these under `ops/names/`:

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `findings.py` (pure) | The finding and reply shapes, the folder's Python files, the refusal check, and whether each quotation is found |
| `ask.py` | The prompt (instruction, reply form, folder and its file list), with `may_read_files=True` and `max_turns=60` |
| `report.py` (pure) | `NAMES.md` data grouped by file, kept and left-out counts, the commit message |
| `run.py` | `run` as steps: ask, check quotations, render, write, return |
| `instruction.md` | The cold-reader question: judge each name from one place it is used |
| `report.md.j2` | The layout of `NAMES.md` |

The same commit registers the operation in `pyproject.toml` (import contracts, coverage, vulture) and `.github/workflows/tools.yml`, and documents it in `ARCHITECTURE.md`. I wouldn't add a request file, since the task doesn't ask for a real run.

## Choices I'd make and report

- **Commit type:** there is no `names` type, so I'd use `chore(names): N findings kept, M left out` rather than change `core`.
- **"The file":** I read it as the file containing the quoted line. Otherwise a badly named file could almost never pass, because a file rarely mentions its own name.
- **"Occurs":** the name must appear as a whole identifier, not inside a longer one.
- **"One folder":** subfolders are included.
- **Bad folder:** a request for a folder with no Python files raises `execution.Fault` before any model call. It gets retried three times, but costs nothing.
