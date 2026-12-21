---
position: words
n: 1
turns: 37
cost_usd: 0.4959783
status: success
---
My next move is a small preparatory commit that removes the word `names` from the kernel. Without it, the new operation can't pass the tests.

## Why that comes first

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) searches the kernel's text for each operation's folder name as a whole word. The new operation is called `names`, and that word is already in `kernel/load.py:13` and `:37` and in `kernel/cli.py:16` and `:24`. As soon as `ops/names/__init__.py` is tracked, the test fails. I found this by reading the code; I haven't run anything.

The matches are ordinary English, not the kernel knowing about an operation. Adding those files to `KERNEL_STILL_NAMES` would break its "may only shrink" rule, and loosening the test would weaken a guard.

## Commit 1: free the word (no change in behaviour)

- `kernel/load.py`: rename `names()` to `operations()`, and reword line 37 to "the operation a request asks for".
- `kernel/cli.py`: call `load.operations`, and change the help to "`list` prints the operations that can be run".
- `tests/kernel/test_kernel.py:36-38`: follow the rename.

## Commit 2: create `ops/shared/` (the audit behaves the same)

The new operation needs logic the audit already has, and no operation may import another. `ARCHITECTURE.md` says such code goes in `ops/shared/`, but that folder doesn't exist, and the layer test would refuse the import.

- `ops/shared/__init__.py`: a `Pure:` docstring.
- `ops/shared/quotation.py`: `file_text`, `collapse_whitespace` and the quotation-in-file check, moved from `ops/audit/findings.py`.
- `ops/shared/shown.py`: `escape_links` and the "turns" and "cost, or unknown" text, moved from `ops/audit/report.py`.
- `tests/test_layers.py`: let an operation import `ops.shared`, with a test that it still can't import another operation.
- `pyproject.toml`: forbid `ops.shared` from importing any operation, and add it to the coverage and vulture paths. Add it to the duplicate-code paths in `.github/workflows/tools.yml`.

## Commit 3: the operation, failing tests first

Tests go in `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`. Then, in `ops/names/`:

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `run.py` | Only the steps: `folder_asked`, `ask_the_model`, `get_findings`, `render_report`, `update_names_file`, then `Succeeded` |
| `ask.py` | The prompt (instruction, reply form, folder and its `.py` files); may read files, `max_turns=60` |
| `findings.py` | The shape (`file`, `name`, `taken_for`, `better_name`, `quote`), the refusal rules and the quotation check |
| `report.py` | The data for `NAMES.md`, grouped by file with kept and left-out counts, and the commit message |
| `instruction.md` | The cold-reader question and what counts as a finding |
| `report.md.j2` | The report's layout |

I'd also add `ops.names` to the lists in `pyproject.toml` and `tools.yml`, and update `ARCHITECTURE.md` (the operations table and who uses each `core` name). I won't add a request file, since the task doesn't ask for a real run.

## Choices I'd make where the account is silent

- **File names as findings:** a file's name often doesn't appear in its own text. Since the name must occur in the file given, `file` will mean the file where the name is used, and the instruction will say so.
- **"Occurs":** whole-word match, so `run` doesn't pass just because `running` is there.
- **Outside the folder:** a file that isn't a tracked `.py` file under the folder is refused.
- **Bad folder:** a request naming a folder with no Python files stops before any model call.
- **Commit message:** `docs(names): N findings kept, M left out`, with the folder in the body so a long path can't exceed the 72-character first line. No commit type fits this operation exactly, and adding one would change `core`.
