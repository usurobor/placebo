---
position: plain
n: 8
turns: 29
cost_usd: 0.46610760000000007
status: success
---
**Next move:** first a tiny separate commit that rewords two kernel files, then the operation, tests first. I wouldn't stop to ask.

**Why the kernel comes first.** `test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) takes every `ops/*/__init__.py` folder name and searches `kernel/` for it as a whole word. This operation is called `names`, and `kernel/cli.py:16,24` and `kernel/load.py:13,37` already use that word in its ordinary sense. Creating `ops/names/__init__.py` would turn the test red.

It also reads only tracked files, so it would pass falsely until the new files are `git add`ed. I'd stage them before running the checks.

## Commit 1: `refactor(kernel)`, free the word
- `kernel/load.py`: rename `names()` to `operation_names()`, and change "a request names" to "a request asks for".
- `kernel/cli.py`: update the call, and change the help text to "`list` prints the operations…".
- `tests/kernel/test_kernel.py:37-38`: update the calls.

I wouldn't add to `KERNEL_STILL_NAMES`, which may only shrink, or loosen the test. The only outside change is the `--help` wording.

## Commit 2: the operation
**First, the failing tests:**
- `tests/ops/test_names.py`: the refusals, the quotation check, the report, the commit message and `run`.
- `tests/integration/test_names_in_sandbox.py`: one request makes one commit with `NAMES.md` and the record.

**Then, in `ops/names/`:**

| File | Contents |
|---|---|
| `__init__.py` | `Pure:` docstring and `MODEL = "sonnet"` |
| `findings.py` | Pure. `Finding(file, name, might_be_taken_for, better_name, quote)`, the reply shape with an example, the folder taken from the request, the refusal reasons and the quotation check |
| `ask.py` | Effects. The prompt (instruction, folder, reply form) and `llm.generate` with `may_read_files=True, max_turns=60` |
| `report.py` | Pure. `NAMES.md`, the template data grouped by file, kept and left-out counts, and `chore(names): N findings kept, M left out` |
| `report.md.j2` | Folder, commit, date, both counts, then the findings by file |
| `instruction.md` | The cold-reader question, the folder rule, and what each field means |
| `run.py` | Get the folder, ask, check quotations, render, write, return `Succeeded` |

**Also:**
- `pyproject.toml`: add `ops.names` to the import contracts, the coverage list and vulture.
- `ARCHITECTURE.md`: there are now four operations; update the model-use table, the folder list and who uses each `core` name.

## How I'd read the account where it is loose
- **`file`** is the file holding the quoted line. This matters for a badly named file, whose name usually appears only where another file imports it.
- **"Occurs"** means as a whole word, so a short name can't match inside a longer one.
- **"Python files of one folder"** includes subfolders.
- **A folder with no Python files** raises `execution.Fault` before any model call.

## What I'd tell you in the report
- **The name stays fragile.** After this, nobody can write "names" in `kernel/`. Renaming the operation or making the test stricter about what counts as naming one would fix that, and both are your call.
- **Some files can't be reported.** If nothing inside the folder mentions a file's name, no finding about it can pass the rules. This bites on a folder like `core`, whose public modules are mostly used from outside it.
- **Some code will be repeated.** The whitespace and link-escaping helpers would be copied from the audit, because one operation may not import another.

I wouldn't add a request file, since the task doesn't ask for a real run. I've only read the code so far; nothing has been run or changed.
