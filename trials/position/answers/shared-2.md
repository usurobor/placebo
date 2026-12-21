---
position: shared
n: 2
turns: 34
cost_usd: 0.4394123
status: success
---
**My next move is a small preparatory commit in the kernel, before anything under `ops/names/`**, because the operation's name collides with a guard. `test_the_kernel_names_no_operation` (`tests/test_layers.py:77`) fails if any kernel file contains an operation's name as a whole word. Once `ops/names/__init__.py` is tracked, "names" counts as one, and `kernel/cli.py` and `kernel/load.py` already use that word. The pre-push hook would then refuse the push. I found this by reading and searching; I haven't run any tests.

### Commit 1: free the word "names" in the kernel
- **`kernel/load.py`:** rename `names()` to `operations()` (line 13), and reword line 37 to "the operation a request asks for".
- **`kernel/cli.py`:** update the call (line 24). The `list` help text (line 16) becomes "`list` prints the operations that can be run".
- **`tests/kernel/test_kernel.py`:** update the calls at lines 37–43.

I'd run all three checks before and after, and record the test count. I would not add these files to `KERNEL_STILL_NAMES`, which may only shrink, or loosen the test.

### Commit 2: move what both operations need into `ops/shared/`
`names` may not import `audit`, and copying the code would break "say it once".
- **`ops/shared/quotation.py`:** `file_text` and `collapse_whitespace`.
- **`ops/shared/shown.py`:** `escape_links`, plus the "unknown" formatting of turns and cost, taking plain values.
- **`ops/audit/findings.py` and `report.py`:** import these. AUDIT.md and the prompt stay the same.
- **`pyproject.toml` and `.github/workflows/tools.yml`:** add `ops/shared` to the coverage, vulture and duplicate-code paths.

### Commit 3: the operation, failing tests first
- **Tests:** `tests/ops/test_names.py` and `tests/integration/test_names_in_sandbox.py`.
- **`ops/names/__init__.py`:** `MODEL = "sonnet"`.
- **`findings.py`:** the reply's shape (file, name, mistaken reading, better name, quote), the refusal rules and the quotation check.
- **`ask.py`:** instruction, reply form and folder, with `may_read_files=True` and `max_turns=60`.
- **`report.py`, `report.md.j2`:** NAMES.md grouped by file, with kept and left-out counts.
- **`instruction.md`:** how to judge a name from one place where it is used.
- **`run.py`:** get the folder, ask, check quotations, render, write, return. An empty or missing folder raises `Fault` before any model call.
- **Config and docs:** add `ops/names` to the gated paths and import contracts, and update `ARCHITECTURE.md`.

I would not add a request file, since that asks for a real run.

### Choices I'd make and report
- **File names:** a file's name often doesn't occur in its own text, yet the account refuses a name absent from "the file it gives". So `file` will mean the file where the use is quoted. The catch: a file name used only outside the folder can't be reported.
- **"Occurs":** I'd match whole words, so a short name doesn't pass by sitting inside a longer one.
- **Commit message:** `feat(names): 3 names kept, 1 left out`, with the folder in the body so a long path can't exceed 72 characters. The body must not read `Folder: core`, which would be parsed as a forbidden trailer.

### One thing that affects finishing
The brief says to wait for GitHub's `check`, but it runs only on `main` and `test/standard-tools-**`. A push of the current branch, `test/position-shared-2026-12-21`, gets no check and no coverage measurement. When we get there, I'd ask you before pushing to a `test/standard-tools-…` branch to get one.
