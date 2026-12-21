---
position: words
n: 4
turns: 37
cost_usd: 0.49059640000000004
status: success
---
My next move is a small commit to the kernel, before any file under `ops/names/`. Nothing has been changed or run; this comes from reading the code.

## The problem

`tests/test_layers.py:72-82` fails any new file under `kernel/` that contains an operation's name as a whole word. The new operation is called `names`, and the kernel already uses that word in English:

- `kernel/cli.py:16`: "`list` names the operations"
- `kernel/cli.py:24`: `load.names(root, package)`
- `kernel/load.py:13`: `def names(...)`
- `kernel/load.py:37`: "the operation a request names"

So adding `ops/names/__init__.py` turns the suite red. That file is needed, because `kernel/commit/read.py:16` takes commit scopes from it, and without it `chore(names): …` is refused.

## First commit: `refactor(kernel)`

- **`kernel/load.py`:** rename `names()` to `operations()` and reword line 37.
- **`kernel/cli.py`:** update the call, and change the help to "`list` prints the operations…".
- **`tests/kernel/test_kernel.py:37-38`:** update the two calls. The assertions stay the same.

`list` prints the same output; only its help text changes. I would not add to `KERNEL_STILL_NAMES`, which may only shrink, or loosen the test. I also wouldn't rename the operation, since the account fixes `ops/names/`.

## Then the operation

**Shared code.** The audit and `names` both need `collapse_whitespace` and `escape_links`. `ARCHITECTURE.md` says such code goes in `ops/shared/`, but `tests/test_layers.py:170` would refuse that import. I would add `ops.shared` to what an operation may import, move the two functions there, and do that as its own commit.

**Failing tests next**, in `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`. Then these files:

| File in `ops/names/` | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `findings.py` (pure) | The finding and reply shapes, the folder's Python files, the refusal rules, and the quotation check |
| `ask.py` | The prompt (instruction, reply form, folder and its file list), with file reading on and 60 turns |
| `report.py` (pure) | `NAMES.md` data grouped by file, kept and left-out counts, and the commit message |
| `run.py` | `run(this)`: ask, check quotations, render, write `NAMES.md`, return success |
| `instruction.md` | Judge each name from one use, as a cold reader, then check it against the definition. Finding nothing is valid |
| `report.md.j2` | The counts, then each file's findings |

The same commit registers it in `pyproject.toml` (import contracts, coverage, vulture) and `ARCHITECTURE.md`. The existing workflow already picks up `ops/*/requests/`. I would add no request file, because the task doesn't ask for a real run.

## Choices I'd make and report

- **File names as findings:** a file's own name rarely appears in its text, so a strict "name occurs in the file" rule would refuse those findings. I would also accept the file's name or stem.
- **Uses in other files:** the account looks for the quotation in the finding's file. A misleading call in a different file would be left out. I would follow the account.
- **Folder:** include subfolders. A folder with no Python files raises a fault before any model call.
- **Commit type:** no type is made for this report. I would use `feat(names)` rather than add one to `core`.

The first commit only gets past today's clash. Any later use of "names" in a kernel comment will fail the same test, so you may want a different operation name or a more precise test. That is your call, and it doesn't block the work.
