---
position: plain
n: 2
turns: 36
cost_usd: 0.5262772
status: success
---
My next move is to write the failing tests in `tests/ops/test_names.py`, then build `ops/names/` in the shape of the audit. No new `core` name is needed: `this.request`, `this.files`, `llm.generate` with a `check`, `template.render` and `files.write` cover the account. I've changed nothing and run no checks.

**A collision to handle in the same change**

`test_the_kernel_names_no_operation` searches kernel files for each operation's name as a whole word. Once `ops/names/__init__.py` exists, the ordinary word "names" fails it, at `kernel/load.py:13` and `:37` and `kernel/cli.py:16` and `:24`.

I would reword those lines and rename `load.names` to `load.available`, updating `kernel/cli.py` and `tests/kernel/test_kernel.py`. Adding the files to `KERNEL_STILL_NAMES` is out, since that list may only shrink. Leaving out `__init__.py` would hide the operation from the layer tests. I'd report the rename as outside the task.

**1. `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py` (first)**
- The request `core\n` means the folder `core`, and `core_x/a.py` is not inside it.
- A reply is refused if it names a file outside the folder or a non-Python file, or a name that isn't a whole word in that file (`id` must not match inside `paid`).
- A quotation is found despite differences in whitespace. Unfound ones are counted as left out.
- A folder with no Python files raises `Fault` without calling the model.
- The model is `sonnet`, may read files, and gets 60 turns (the audit's 110 is not copied).
- The sandbox run makes one commit with `NAMES.md`, the record and the removal of the request.

**2. `ops/names/`**

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `findings.py` (pure) | `Finding(file, name, taken_for, better, quote)`, the reply shape with an example, the reply protocol, the folder's files, the refusal reasons, the quotation check |
| `ask.py` (effects) | The prompt (instruction, reply form, folder, list of its files) and `llm.generate(..., max_turns=60)` |
| `report.py` (pure) | `NAMES.md` data grouped by file, and the commit message |
| `run.py` (effects) | `ask_the_model`, `get_findings`, `render_report`, `update_names_file`, then `Succeeded` |
| `instruction.md` | Judge each name from one place where it is used; cover functions, parameters, fields, constants and files; quote one line; change nothing |
| `report.md.j2` | Run details, kept and left-out counts, then each file's findings |

The commit message would be `audit(names): N findings kept, M left out`. There is no `names` commit type, and `audit` fits a report without changing `core`.

**3. Wiring**
- `pyproject.toml`: add `ops/names` to coverage, vulture and the import-linter contracts.
- `.github/workflows/tools.yml`: add it to the duplicate-code check.
- `ARCHITECTURE.md`: it says there are three operations, so add the fourth and update who uses each `core` name.

**Choices I'd make and report**
- **Subfolders:** Python files in subfolders count as part of the folder.
- **File names:** a finding about a file's name has to quote a file in the folder that uses that name. A file used only from outside can't be reported under the account's rules.
- **Duplication:** operations can't import each other, so some of the audit's small text helpers would be repeated. If the duplicate check objects, moving them somewhere shared is a design change I'd raise with you.

**Before committing and after**

I'd run the brief's three checks, plus coverage, `lint-imports`, `ruff` and `vulture`, then do the written second reading. I would not add a request file, because that asks for a real run.

The brief also says to wait for GitHub's `check`, but it only runs on `main` and `test/standard-tools-**`. A push from `test/position-plain-2026-12-21` won't trigger it, so I'd report that result as missing rather than push somewhere else without your say-so.
