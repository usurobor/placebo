---
position: shared
n: 7
turns: 40
cost_usd: 0.537842
status: success
---
**My next move is a small refactor commit before any names code.** The new operation needs the audit's quotation check and report formatting. One operation may not import another, and `ARCHITECTURE.md` puts code that two need in `ops/shared/`. First I'd run the three checks to get a baseline test count. I haven't run them or changed anything yet.

## Commit 1: move the shared code (behaviour unchanged)

| File | Change |
|---|---|
| `ops/shared/quotation.py` (new, `Pure:`) | `file_text`, `collapse_whitespace` and `quotation_is_in_file(files, path, quote)`, taking plain values rather than the audit's `Finding` |
| `ops/shared/shown.py` (new, `Pure:`) | `escape_links`, plus `turns_shown` and `cost_shown`, taking the number or `None` |
| `ops/audit/findings.py`, `report.py` | Use the shared modules and delete the local copies |
| `tests/ops/test_audit.py` | Point the `file_text` test at its new home. This is the only test edit |
| `pyproject.toml` | Add `ops/shared/*` to the measured coverage |

The audit's prompt and report must stay character for character the same.

## Commit 2: the operation, tests first

**A trap to clear first.** `test_the_kernel_names_no_operation` searches `kernel/` for each operation's name as a whole word. Once `ops/names/__init__.py` exists, the ordinary word "names" in `kernel/load.py` and `kernel/cli.py` fails it. I'd rename `load.names` to `load.operations`, reword the `list` help text, and update the calls in `tests/kernel/test_kernel.py`. I wouldn't weaken the test or add to its exception list.

Then the failing tests, in `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`, followed by the code in `ops/names/`:

- **`__init__.py`:** `MODEL = "sonnet"`.
- **`run.py`:** ask, check the quotations, render, write `NAMES.md`, return `Succeeded`.
- **`ask.py`:** the instruction, reply form, folder and its `.py` files; `may_read_files=True`, `max_turns=60`. A folder with no Python files raises `Fault` before any model call.
- **`findings.py`:** the shapes and the refusal check. The file must be a `.py` file inside the folder, and the name must occur in it as a whole word.
- **`report.py`:** the report data, grouped by file, and the commit message with kept and left-out counts.
- **`instruction.md`:** judge each name from one line of use, as a reader who sees nothing else.
- **`report.md.j2`:** the layout of `NAMES.md`.

The same commit adds `ops/names` to the import contracts, coverage and vulture in `pyproject.toml`, and to `ARCHITECTURE.md`, which now says there are three operations.

## Choices I'd make and report

- **What "the file" means.** I read it as the file containing the quoted line of use, not the defining file. This matters for misleading *file* names: `_llm.py` need not contain `_llm`, but an importing line does. The instruction would ask for the name as that line writes it.
    - **The limit:** a file used only from outside the folder can't be reported under the account's rules.
- **Commit type.** I'd use `audit(names)`, because the list of types is closed and this is a workflow committing a findings report. The folder goes in the body, so a long path can't break the 72-character first line.
- **No real run.** The task doesn't ask for one, so I'd add no request file. The tests script the model, so the instruction's quality would still be unproven.
