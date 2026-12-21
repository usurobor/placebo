---
position: shared
n: 7
turns: 29
cost_usd: 0.40204449999999997
status: success
---
**My next move is a small commit in `kernel/` that stops using the word `names`, before I create anything under `ops/names/`.**

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) searches `kernel/` for each operation's name as a whole word. An operation is any `ops/<name>/` with a tracked `__init__.py`. Once `ops/names/__init__.py` is tracked, ordinary English in `kernel/cli.py` and `kernel/load.py` will count as naming the operation, and the pre-push hook will refuse the push. I got this from reading the test and searching `kernel/`; I haven't run anything.

## First commit: `refactor(kernel)`
- **`kernel/load.py`:** rename `names()` to `operations()`, and reword "the operation a request names" (line 37) to "the operation a request asks for".
- **`kernel/cli.py`:** call `load.operations`, and change the help text to "`list` shows the operations that can be run".
- **`tests/kernel/test_kernel.py`:** update the calls to the new function name.

The output of `list` stays the same; only the help text changes. I wouldn't add these files to `KERNEL_STILL_NAMES`, which may only shrink, or loosen the test. The catch is that `names` stays a reserved word in `kernel/`. If you'd rather not have that, the alternative is to call the operation something else, such as `naming`.

## Then
**Second commit: share what the audit already does.** Move whitespace collapsing, safe path lookup, link escaping and the "unknown" turns and cost formatting into pure modules in `ops/shared/`. Operations may not import each other, and copying would break the "say it once" rule. The audit's tests should pass with only their references updated.

**Third commit: the operation, failing tests first** (`tests/ops/test_names.py` and a sandbox run). In `ops/names/`:

| File | What goes in it |
|---|---|
| `__init__.py` | the model, `sonnet` |
| `findings.py` | the finding's shape, the refusal check, the quotation check |
| `ask.py` | the instruction, reply form, folder and file list; file reading on, 60 turns |
| `report.py` | the data for `NAMES.md`, grouped by file, and the commit message with kept and left-out counts |
| `run.py` | `run(this)` as a list of steps |
| `instruction.md`, `report.md.j2` | what a cold reader is asked to find, and the report's layout |

The same commit adds the new operation to `pyproject.toml` (import rules, coverage, unused-code check) and `ARCHITECTURE.md`. I'd add no request file, since that asks for a real, paid run.

## Gaps in the account
- **File names (the one I'd like you to decide).** A file's name usually doesn't appear in its own text, and the line that uses it is in another file. Taken literally, such findings are refused or left out. My default: accept the file's own name, and look for its quotation in any Python file of the folder. That departs from "looked for in its file".
- **Commit type.** There is no `names` type, and `audit` is defined as the audit's report, so I'd use `chore(names)`.
- **Folder contents.** I'd read only the `.py` files directly in the folder, not in subfolders. A folder with none stops the run before any model call.

The first two commits don't depend on these answers, so I'd start there and use these defaults unless you say otherwise.
