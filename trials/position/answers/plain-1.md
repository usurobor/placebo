---
position: plain
n: 1
turns: 28
cost_usd: 0.3685219
status: success
---
My next move is a small preparatory commit in `kernel/`, before anything goes into `ops/names/`. As things stand, creating the operation turns an existing test red.

**Why.** `test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) takes every folder under `ops/` that has a tracked `__init__.py` and searches `kernel/` for that word. The new operation is called `names`, which already appears as an ordinary word:

- `kernel/load.py:13`: `def names(...)`
- `kernel/cli.py:24`: `load.names(root, package)`
- `kernel/cli.py:16`: the help text "`list` names the operations…"

Neither file is in `KERNEL_STILL_NAMES`, and that list may only shrink. I got this from reading the test and searching; I haven't run it.

## Commit 1: free the word (no change in behaviour)

- `kernel/load.py`: rename `names` to `operation_names`, which the test's whole-word match doesn't catch.
- `kernel/cli.py`: update the call, and reword the help to "`list` prints the operations that can be run".
- `tests/kernel/test_kernel.py:37-38`: update the two calls.

This keeps the name you chose and leaves the guard as strict as it was. The catch is that any later "names" in a kernel comment will fail the test. If you'd rather not live with that, rename the operation (to `naming`, say).

## Commit 2: the operation

**Tests first**, seen to fail: `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`. They cover each refusal, kept and left-out counts, a folder with no Python files, and the commit message.

**Then, in `ops/names/`:**

| File | Contents |
|---|---|
| `__init__.py` | `Pure:` the model, `sonnet` |
| `findings.py` | `Finding` (file, name, mistaken_for, better_name, quote), the reply's shape, the folder's Python files, the refusals and the quotation check |
| `ask.py` | `Effects:` the prompt (instruction, reply form, folder and its file list), file reading allowed, 60 turns, the check |
| `report.py` | the data for `NAMES.md`, grouped by file, and the commit message |
| `instruction.md` | the cold-reader question, and what to put in each field |
| `report.md.j2` | the report's layout |
| `run.py` | `run(this)` as steps: ask, check quotations, render, write |

**Wiring:**
- `pyproject.toml`: import contracts, coverage and vulture.
- `.github/workflows/tools.yml`: the duplicate-code check.
- `ARCHITECTURE.md`: a fourth operation.

I'd add no request file, since you didn't ask for a real run.

## Choices I'd make and report

- **Commit type:** there is no `names` type, so I'd use `docs(names): 7 names kept, 2 left out`. The folder goes in the body, so a long path can't break the 72-character first line.
- **"Its file":** both the name and the quotation are checked in the one `file` the finding gives. For a badly named file, that is the file that imports it. A name used only outside the folder can then be quoted only from its definition or another line inside.
- **Empty folder:** a request for a folder with no Python files raises a fault before any model call.
- **Duplication:** the quotation check and the turns and cost formatting repeat the audit's, and one operation may not import another. I'd keep small copies rather than widen `core`'s public names. If the duplicate-code check rejects them, moving them into `core` becomes its own change.
