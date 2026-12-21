---
position: place
n: 3
turns: 34
cost_usd: 0.44378809999999996
status: success
---
My next move is not in `ops/names/` yet. I would first clear a collision in `kernel/`, because **the operation's name, `names`, will fail an existing test.**

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) takes every `ops/<x>/__init__.py` as an operation. It then searches the files in `kernel/` for `\bx\b`. The kernel already uses the ordinary word "names" in `kernel/load.py` and `kernel/cli.py`. I found this by reading the code; I haven't run anything.

The test reads `git ls-files`, so it stays green while the new files are untracked. I would `git add` them before running the checks.

## First change: a small refactor, in its own commit

| File | Change |
|---|---|
| `kernel/load.py` | Rename `names()` to `operations()`. Reword the `find` docstring ("the operation a request names"). |
| `kernel/cli.py` | Call `load.operations`. Reword the `list` help text to drop "names". |
| `tests/kernel/test_kernel.py` | Update the three calls at lines 37–43. The assertions stay the same. |

I would not add these files to `KERNEL_STILL_NAMES`, which may only shrink, or loosen the test. The one visible difference is the wording of the `--help` text.

## Then the operation, tests first

1. **`tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`:** cover the folder filter, both refusals, found and missing quotations, the counts in the commit message and a single commit holding `NAMES.md`. Coverage must reach every line and branch.
2. **`ops/shared/quotation.py`:** move `collapse_whitespace` here from the audit, so both operations use one copy. `ops/audit/findings.py` and `report.py` import it, and the audit behaves as before.
3. **`ops/names/`:**

| File | Contents |
|---|---|
| `__init__.py` | Docstring only |
| `findings.py` (Pure) | The finding and reply shapes, which Python files are in the folder, why a reply is refused, and whether each quotation is found |
| `ask.py` (Effects) | The prompt (instruction, reply form, folder), `sonnet`, file reading on, 60 turns |
| `report.py` (Pure) | Data for `NAMES.md` grouped by file, kept and left-out counts, and a `feat(names): …` commit message |
| `run.py` (Effects) | `run(this)` as ask, check quotations, render, write |
| `instruction.md` | The cold-reader question and what to return for each finding |
| `report.md.j2` | The layout of `NAMES.md` |

4. **Registration:**
   - `pyproject.toml`: import contracts, coverage and vulture paths, and template field names vulture can't see.
   - `.github/workflows/tools.yml`: add `ops/names` to the duplicate-code check.
   - `ARCHITECTURE.md`: a fourth operation, and `names` as another user of the `core` names it calls.

I would add no request file, since the task doesn't ask for a real run. Besides the brief's three checks, I would run `lint-imports`, `ruff`, `vulture` and the `pylint` duplicate check, because GitHub gates on them too.

## Gaps in the account, and how I would fill them

- **File names:** a badly named file is a valid finding, but its name often doesn't occur in its own text. Taken literally, the refusal rule would reject it, so I would also accept the file's own name or stem.
- **Quotations:** "its file" means the file where the finding's name is. A misleading use in another file therefore can't be quoted. I would follow the account and say so in the report.
- **Bad folder:** if the request names a folder with no Python files, I would raise `execution.Fault` before calling the model.
