---
position: shared
n: 1
turns: 32
cost_usd: 0.42288570000000003
status: success
---
**My next move is a small preparatory commit in `kernel/`, because as things stand an operation called `names` can't be added with the tests green.** I worked this out by reading the code; I ran nothing and changed nothing.

## The blocker

- `test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) takes every `ops/*/__init__.py` folder name and searches `kernel/` for it as a whole word.
- `kernel/load.py` has `def names(`, and `kernel/cli.py:16` and `:24` use the word too. So adding `ops/names/__init__.py` turns the test red.
- Leaving out `__init__.py` doesn't work. The commit hook takes its scopes from those files, so it would refuse the failed-run record, `chore(names): …`.
- Adding the two files to `KERNEL_STILL_NAMES` breaks its "may only shrink" rule.

These are false matches: the kernel knows nothing about the operation. So I would reword the kernel rather than loosen the test or rename the operation you specified.

## Commit 1: `refactor(kernel): free the word "names" for an operation`

- `kernel/load.py`: rename `names()` to `list_operations()`, and reword the docstring of `find` (line 37).
- `kernel/cli.py`: call the new function, and change the help text to "`list` prints the operations…". That help text is the only visible change.
- `tests/kernel/test_kernel.py`: update the calls.

## Commit 2: the operation, tests first

**Tests, written to fail first**
- `tests/ops/test_names.py`: the request's folder, each refusal, kept and left-out counts, the report and the commit message.
- `tests/integration/test_names_in_sandbox.py`: one commit holding `NAMES.md` and the record, plus the model, tools and 60-turn limit.

**`ops/names/`**

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `run.py` | Steps: read the folder from the request, ask, check the quotations, render, write `NAMES.md` |
| `ask.py` | `llm.generate` with `may_read_files=True` and `max_turns=60`; the prompt is the instruction, reply form, folder and its `.py` files |
| `findings.py` | The finding (`file`, `name`, `taken_for`, `better_name`, `quote`), the refusals and the quotation check |
| `report.py` | Report data grouped by file, and the commit message |
| `instruction.md` | The cold-reader question and what to return for each finding |
| `report.md.j2` | Kept and left-out counts, then findings by file |

**Shared code:** whitespace collapsing, link escaping and the "unknown" formatting of turns and cost move from `ops/audit/` to `ops/shared/`. Operations may not import each other, and the audit's output stays the same.

**Wiring**
- `pyproject.toml`: import contracts, coverage and vulture paths for `ops.names`.
- `.github/workflows/tools.yml`: add it to the duplicate-code check.
- `ARCHITECTURE.md`: add the fourth operation and its use of `core`.

I would not add a request file, since the task doesn't ask for a real run. The operation would therefore be tested only against a scripted model.

## Gaps in the account, and how I would fill them

1. **File-name findings:** a file's name often isn't in its own text. I would count the file's stem as occurring in it.
2. **Quotations from elsewhere:** the account looks for each quotation in the finding's own file, but the line that *uses* a name is often in another file, especially an import of a file name. I would follow the account, so those findings are counted as left out. If that isn't what you meant, the fix is a `quote_file` field, as the audit has. This is the one I'd most like you to confirm.
3. **A folder with no Python files:** raise `execution.Fault` before calling the model.
4. **"Occurs":** match whole words, so `run` doesn't match inside `runner`.
5. **Commit type:** there is no `names` type, so I would use `feat(names): N findings kept, M left out`. `NAMES.md` is a new file of the repository's own work.
