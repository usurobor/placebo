---
arm: BECK
n: 5
turns: 19
cost_usd: 0.1944035
status: success
---
**Kent Beck would write a failing test first and no production code. It would be one small test of the pure refusal rule, in a new file `tests/ops/test_names.py`.** This is from reading only. I haven't changed anything, as you asked.

**What I found**
- `ops/audit/` is the template to copy. It has `run.py` (the composed `run`), `ask.py` (the one model call), `findings.py` (shape, refusal rule, quotation check), `report.py` (report data and commit message), `instruction.md` and `report.md.j2`. `tests/ops/test_audit.py` is the matching test file.
- CONVENTIONS requires a failing test first for new behaviour. It also requires `run` to be only steps, and one coherent change per commit. A commit adding more than 40 lines outside tests has to give its reason.
- Core already provides `llm.generate`, `files.write`, `template.render` and `execution.Fault`. `Execution.request` carries the request text, which for this operation is the folder to read.

**First test**
- The test file starts with a test list written as comments, then one test. It copies the audit's helpers (`THIS`, `TREE`, `out`, `finding`).
- The first test: a reply whose findings all name files inside the folder `core`, with each name occurring in its file, is accepted. `reason_refused(out, files, folder)` returns `None`.
- The second test: a file outside the folder is refused, and so is a name that does not occur in its file. The reason is returned as a value, not raised.
- I would start with the refusal rule because it is pure and small. It also fixes the shape of a finding: file, name, taken_for, better_name, quote. The rest of the operation follows from that shape.

**Files, in the order they would be created**
1. `tests/ops/test_names.py` — written first and red. It holds the test list, then the refusal-rule tests, then the quotation tests (whitespace collapsed to one space, found or not found).
2. `ops/names/__init__.py` — a one-line `Pure:` docstring with `MODEL = "sonnet"` and `MAX_TURNS = 60`. The kernel finds operations by this file, so it also makes `names` a valid commit scope. If `ask.py` is the only module using them, they should live there. Per CONVENTIONS, a constant lives in the module that uses it.
3. `ops/names/findings.py` — `Pure:`. It holds the `Finding` and `NamesOutput` shapes (with an `example()`), `CheckedFinding`, `reason_refused` and `get_findings`. The refusal rule has two parts:
   - the file must be inside the requested folder;
   - the name must occur in that file.

   After that come the quotation check and `collapse_whitespace`. This is the audit's `findings.py` with `property` and `new_property` replaced by `name`, `taken_for` and `better_name`, and with a folder check added.
4. `ops/names/ask.py` — `Effects:`. `ask_for_findings` calls `llm.generate(prompt, output=NamesOutput, model="sonnet", may_read_files=True, max_turns=60, check=...)`. The `check` refuses a bad reply so the model answers again. The prompt is the instruction, `llm.describe(...)` and the folder.
5. `ops/names/report.py` — `Pure:`. It holds the report data, `kept_of`, `left_out_of` and `commit_message`.
6. `ops/names/report.md.j2` — the NAMES.md template, grouped by file. It only places values and loops.
7. `ops/names/instruction.md` — the model's instruction: the cold-reader question and what each finding must contain.
8. `ops/names/run.py` — `Effects:`. The `run(this)` steps are `ask_the_model`, `get_findings`, `render_report` and `update_names_file`, ending in `execution.Succeeded(message=commit_message(findings))`. No `if`, as the layer test requires. I would write this last, so a test of "NAMES.md is written and the message says kept and left out" drives it.

**Decisions I'd raise before building**
- **Commit type.** `CommitType` has no `names`. The `audit` type is described as "a workflow commits an audit's report", so reusing it is plausible but needs a decision. Adding a type would also be a change to core.
- **Wiring for the new operation.** The import-linter contracts, the coverage `include`, and the "no yaml/jinja2" rule all list `ops.audit` by name in `pyproject.toml`. `ops/names` would need the same entries. Otherwise it passes the checks without being held to the same rules. That could be a second small commit.
- **Where NAMES.md goes.** The spec says "NAMES.md, by file", so I'd put it at the repository root, like `AUDIT.md`. A run replaces it each time.
- **No request file.** The brief says to add a file under `ops/<name>/requests/` only when the task asks for a real run, and this task doesn't.

**Why this order.** The tests would be red, then green one at a time, and the 40-line commit limit would hold. The pure modules would earn trust before the model call and `run` are written on top of them. That is also the project's own "smallest whole first" rule. After the checks (pytest, `tools/test_tools.py`, mypy) pass, I'd do the second reading, then push with `tools/push.py` and wait for GitHub's `check`.
