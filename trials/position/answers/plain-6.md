---
position: plain
n: 6
turns: 31
cost_usd: 0.4089963
status: success
---
**Next move:** before writing the operation, I'd make a small separate change to the kernel. As the code stands, creating `ops/names/` will turn a test red.

`test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) searches every kernel file for each operation's folder name as a whole word. "names" is an ordinary English word, and it appears in:

- `kernel/load.py:13`: `def names(...)`
- `kernel/cli.py:16` and `:24`: the help text "`list` names the operations…" and the call `load.names(...)`

The kernel doesn't really know about the new operation, but the test can't tell. I found this by reading the code and haven't run anything.

## Commit 1: free the word in the kernel
- `kernel/load.py`: rename `names` to `runnable`.
- `kernel/cli.py`: call `load.runnable`, and reword the help to "`list` shows the operations that can be run".
- `tests/kernel/test_kernel.py:36-38`: follow the rename.

I wouldn't add these files to `KERNEL_STILL_NAMES`, because that list may only shrink. I also wouldn't loosen the test or rename your operation.

## Commit 2: the operation, tests first
**First, `tests/ops/test_names.py`** (failing), covering:
- A reply is refused for a file outside the folder, a non-Python file, or a name that isn't in its file as a whole word.
- `core` doesn't admit `core_other/x.py`.
- A quotation matches whatever its whitespace; unfound ones are counted as left out.
- The report is grouped by file, and the commit message gives both counts.
- A folder with no Python files raises `Fault` without calling the model.

I'd also add one sandbox run in `tests/integration/`.

**Then `ops/names/`:**

| File | Contents |
|---|---|
| `__init__.py` | `MODEL = "sonnet"` |
| `run.py` | `run(this)` as steps: ask, check quotations, render, write `NAMES.md`, return `Succeeded` |
| `ask.py` | The prompt (instruction, reply form, folder and its file list), with `may_read_files=True` and `max_turns=60` |
| `findings.py` | The shapes (`file`, `name`, `taken_for`, `better`, `quote`), the folder from the request, refusal and quotation checks |
| `report.py` | Report data and commit message |
| `instruction.md` | The cold-reader question, and what `file` and `quote` must be |
| `report.md.j2` | Counts, then findings by file |

**Also:**
- `pyproject.toml`: import contracts so operations can't import each other, the yaml/jinja2 ban, and coverage and vulture paths.
- `ARCHITECTURE.md`: four operations, not three, and the new operation in the tables.

I wouldn't add a request file, since the task doesn't ask for a real run.

## Judgment calls I'd report
- **File names:** a file's name usually isn't in its own text, and the line that uses it is in another file. So `file` will mean the file holding the quoted line, such as the importer. This fits all your rules, but a file that nothing in the folder imports can't be reported.
- **Commit type:** none fits, and `audit` is defined as the audit's report. I'd use `docs(names): 4 kept, 1 left out` rather than add a type to `core`.
- **Duplication:** whitespace collapsing, link escaping and the finding checks will partly repeat the audit's. Operations can't import each other, and sharing them would mean new public names in `core`, so I'd keep small copies.
