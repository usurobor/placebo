---
arm: PRAGMATIC
n: 4
turns: 15
cost_usd: 0.1062188
status: success
---
**What Hunt and Thomas would do first: write a failing test, and build the thinnest end-to-end path (a "tracer bullet") by copying the audit's layout. They wouldn't start by writing the model instruction.**

I read the brief, `ops/names/ACCOUNT.md`, `CONVENTIONS.md`, all of `ops/audit/` and the head of `tests/ops/test_audit.py`. I did not read `ARCHITECTURE.md`, the hooks, `tests/test_layers.py` in full, or the other tests. I changed no files.

**Why**

- The names operation has the same shape as the audit. Both make one model call that may read files. Both check the reply, keep findings whose quotation is found, and write a report.
- Both put a quotation check in a pure module, a model call in `ask.py`, a template and data in `report.py`, and a composed `run` in `run.py`.
- This matches "don't repeat yourself" and "tracer bullet". The repo's CONVENTIONS also require "name the standard way first". Here the standard way is the sibling operation.
- CONVENTIONS also requires a failing test first for new behaviour. So the first file is a test, not code.

**Files, in the order I'd start**

1. **`tests/ops/test_names.py`** (new, written first, failing). It follows `tests/ops/test_audit.py`: a small `TREE`, a `THIS` execution with `request="core"`, a stand-in for `llm.generate`, and a recorder for `files.write`. The first tests would pin the refusal rules from ACCOUNT.md:
   - A reply naming a file outside the requested folder is refused.
   - A reply whose name does not occur in the file it gives is refused.
   - A quotation found with runs of whitespace counted as one is kept.
   - A quotation not found is counted as left out.
   - The commit says how many were kept and how many left out.
   - The model call uses `sonnet`, `may_read_files=True` and `max_turns=60`.
   - `run(this)` writes `NAMES.md` and returns `Succeeded`.

2. **`ops/names/__init__.py`**. It holds `MODEL = "sonnet"`, with a `Pure:` docstring like the audit's. Both modules that need the model name import it from here, so it has one home.

3. **`ops/names/findings.py`** (`Pure:`). It holds:
   - `Finding` with the fields file, name, taken_for, better_name, quote.
   - A `NamesOutput` shape with an `example()`.
   - `CheckedFinding` with `quote_found`.
   - `reason_refused(out, files, folder)`, which checks that each file is inside the folder, exists, and contains the name.
   - `get_findings`.

   The audit's `file_text`, `collapse_whitespace` and `quotation_is_in_file` are the same logic. I'd import them rather than copy them. If importing across operations breaks a layer test, I'd move them to a shared home. I'd check `tests/test_layers.py` before choosing.

4. **`ops/names/ask.py`** (`Effects:`). It holds `INSTRUCTION = "instruction.md"`, `MAX_TURNS = 60`, and `ask_for_findings`. The prompt is the instruction, then `llm.describe(NamesOutput, example)`, then the request folder.

5. **`ops/names/report.py`** (`Pure:`). It holds `REPORT = "NAMES.md"`, `TEMPLATE`, a frozen `ReportData` grouped by file, and `commit_message`. The commit says "N findings, M left out". The commit `type` may need a new allowed value in `core/_commit.py`, so I'd check that.

6. **`ops/names/report.md.j2`**. It places values and loops over files and findings. It computes nothing.

7. **`ops/names/instruction.md`**. It tells the model to report only names that would mislead a cold reader. For each one it gives the file, the name, what a reader might take it for, a better name, and one quoted line that uses it.

8. **`ops/names/run.py`**. It holds `run(this)` as a short list of steps: ask, check, render, write, then return `Succeeded`. It holds no constants.

**Open points I'd settle before writing code**

- The first test would show whether the name must be checked inside the quoted line or anywhere in the file. ACCOUNT.md says the name must occur in the file and the quotation must be found.
- The folder comes from `this.request`. A path that escapes the root (`..`, a leading `/`) needs a refusal, as in the audit's `file_text`.
- Whether the hooks and the layer tests need the new package registered. I'd check `pyproject.toml`, `tools/test_tools.py` and `.github/workflows/tools.yml`.

I would not add a `ops/names/requests/` file, because the brief says to add one only when the task asks for it. I would not touch anything under `runs/`.
