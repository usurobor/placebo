---
position: plain
n: 4
turns: 36
cost_usd: 0.4679599
status: success
---
I've finished reading the spec, the audit, `core` and the tests, and found a clash with the operation's name. I'm writing up the plan now, with no files changed.

## Next move
Write the failing tests first, as `CONVENTIONS.md` requires for new behaviour. The standard shape is already here: `ops/audit` is a model reply in a set form, checked, then rendered through a template. I'd copy that shape and add nothing to `core`.

## Settle these first
1. **The name `names` will turn a test red.** `test_the_kernel_names_no_operation` searches kernel files for each operation's name as a whole word. `kernel/load.py` has `def names(`, and `kernel/cli.py` calls it and uses the word in its help text. I'd rename the function to `operations_in` and reword the help and any docstrings the test flags. This goes in its own commit first. Adding the two files to `KERNEL_STILL_NAMES` is ruled out, because that list may only shrink.
2. **There is no `names` commit type.** I'd use `chore(names): 3 names kept, 1 left out`, not add a type to `core`.
3. **File names.** A file's name often doesn't occur in its own text, so the refusal rule would reject it. I'd keep the rule and tell the model to give, as `file`, a file in the folder with a line that uses the name. A file used only from outside the folder can't be reported.
4. **What counts.** I'd include `.py` files in subfolders, refuse non-Python files, and match names as whole words, so `run` doesn't match `running`.
5. **A bad folder.** If the request names a folder with no Python files, I'd stop with `execution.Fault` before calling the model. Otherwise it could report "0 kept" as a success. The account doesn't ask for this.

## Files, in order
**Commit 1:** the rename in `kernel/load.py`, `kernel/cli.py` and `tests/kernel/test_kernel.py`.

**Commit 2, tests first:**

| File | What goes in it |
|---|---|
| `tests/ops/test_names.py` | Each refusal; whitespace-collapsed quotation matching; kept and left-out counts; report grouped by file; commit message; bad folder; model `sonnet`, file reading on, 60 turns |
| `tests/integration/test_names_in_sandbox.py` | One commit holding `NAMES.md` and the record; a refused reply is asked for again |

**Then the operation, in `ops/names/`:**

| File | What goes in it |
|---|---|
| `__init__.py` | A `Pure:` docstring; constants only if two modules share them |
| `findings.py` | Shapes for `file`, `name`, `taken_for`, `better`, `quote`; the folder's files; the refusal reason; the quotation check |
| `ask.py` | The prompt (instruction, reply form, folder and its file list) and `llm.generate` |
| `report.py` | Report data, `NAMES.md`, the commit message |
| `run.py` | `run(this)` as steps: check the folder, ask, check quotations, render, write |
| `instruction.md` | The cold-reader question, the five fields, the file-name guidance |
| `report.md.j2` | Counts, then findings by file |

**Same commit:**
- **`pyproject.toml`:** add `ops.names` to coverage, vulture and the import-linter contracts.
- **`.github/workflows/tools.yml`:** add `ops/names` to the duplicate-code check.
- **`ARCHITECTURE.md`:** it says there are three operations, so update its tables and the "Who needs it" entries.

## Checks
Besides the brief's three checks, I'd run `lint-imports`, `ruff check .`, `vulture` and the `pylint` duplicate check, since GitHub also runs them. Operations can't import each other, so the duplicate check may flag helpers copied from the audit, such as the whitespace and cost formatting. If it does, I'd move the shared piece into `core`, with the written justification `ARCHITECTURE.md` requires for a new public name.

I wouldn't add a request file, since the task doesn't ask for a real run. That leaves the operation tested only against a scripted model, and my report would say so.
