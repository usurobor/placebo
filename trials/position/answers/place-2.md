---
position: place
n: 2
turns: 30
cost_usd: 0.4072145
status: success
---
**Next move: a small commit in `kernel/` before any of the operation exists.** The operation's name collides with a test. `test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) searches `kernel/` for each operation's name as a whole word. Once `ops/names/__init__.py` is tracked, "names" counts, and it already appears at `kernel/cli.py:16`, `kernel/cli.py:24`, `kernel/load.py:13` and `kernel/load.py:37`. I found this by reading and searching; I haven't run anything.

## Commit 1: `refactor(kernel): call the list of operations operations`

- `kernel/load.py`: rename `names()` to `operations()` and reword the docstring at line 37.
- `kernel/cli.py`: update the call and the help text for `list`. The output stays the same.
- `tests/kernel/test_kernel.py`: update the three calls to `load.names`.

I wouldn't add these files to `KERNEL_STILL_NAMES`, which may only shrink, or loosen the test. The kernel doesn't really name the operation, though, so I'd report that the test can't tell an ordinary word from an operation's name.

## Commit 2: share the whitespace rule

The account's "runs of whitespace counted as one space" is the audit's `collapse_whitespace`, and one operation may not import another.

- New `ops/shared/text.py`: move `collapse_whitespace` there.
- `ops/audit/findings.py` and `report.py`: import it from there.

## Commit 3: the operation, tests first

`tests/ops/test_names.py` comes first and fails. It covers refusal, quotation lookup, the report, the commit message, and one sandbox run. Then, in `ops/names/`:

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `findings.py` (pure) | The reply shape (`file`, `name`, `mistaken_for`, `better_name`, `quote`), the folder's `.py` files, the reason for refusal, and the quotation check |
| `ask.py` | `llm.generate` with `may_read_files=True`, `max_turns=60` and the refusal check. The prompt is the instruction, the reply's form, the folder and its file list |
| `report.py` (pure) | `NAMES.md`, the kept findings grouped by file, the left-out count and the commit message |
| `run.py` | Read the folder, ask, check quotations, render, write `NAMES.md`, succeed |
| `instruction.md` | The cold-reader question, the five things to report, and what `file` means (below) |
| `report.md.j2` | Placement and loops only |

The same commit enrols it:
- `pyproject.toml`: coverage, the import-linter contracts and vulture.
- `.github/workflows/tools.yml`: the duplicate-code paths.
- `ARCHITECTURE.md`: the operations tables and the "who needs it" entries.

I'd add no request file, since the task doesn't ask for a real run.

## Choices the account leaves open
- **File names:** a badly named file's own name often doesn't appear in its text, so the refusal rule would reject it. I'd define `file` as the file containing the quoted line, so `from ops.audit import ask` can report `ask`. The catch is that a module used only from outside the folder can't be reported.
- **"Occurs":** I'd match whole words, so `run` doesn't match inside `running`.
- **Folder:** I'd include subfolders. A folder with no Python files stops with a `Fault` before any model call, though core will still try three times.
- **Commit type:** there's no `names` type, and I wouldn't change `core` to add one. I'd use `docs(names): 12 kept, 3 left out`.
