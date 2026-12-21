---
arm: BECK
n: 1
turns: 13
cost_usd: 0.1134571
status: success
---
**Kent Beck would write a test first, and it would be a failing one. He would not start with `run.py` or the instruction. He'd list the behaviours, pick the smallest one, and write a test for it that fails for the right reason.**

I only read files. I haven't checked how operations get registered, so `ops/names/__init__.py` and any registry entry are inferred from `ops/audit/`.

**Why a test first.** CONVENTIONS.md says "A failing test comes first for new behaviour." `ops/audit/` is a working sibling with the same shape: ask a model, check the reply, find quotations, write a report. The audit's tests (`tests/ops/test_audit.py`) already show how to stub `llm.generate` and `files.write`. So the design is mostly known, and the open question is the order of the steps.

**The test list, which goes at the top of the first test file or in a scratch note:**
1. A reply naming a file outside the requested folder is refused.
2. A reply naming a name that isn't in the file it gives is refused.
3. A quotation is found with whitespace runs collapsed, and the finding is kept. Otherwise it is left out.
4. The report groups kept findings by file.
5. The commit message says how many were kept and how many left out.
6. `run(this)` calls the model with `sonnet`, file reading and 60 turns, writes `NAMES.md` and returns `Succeeded`.

**What goes in first: `tests/ops/test_names.py`, with only test 1.**
- It builds a small tree such as `{"core/a.py": "def f(): ..."}`. The request text is `core`.
- It asserts that `reason_refused(out(finding(file="ops/x.py")), TREE, folder="core")` returns a reason that quotes the path.
- It asserts that a file inside the folder returns `None`.
- It fails now because the module doesn't exist.

Test 1 comes first because it is the smallest whole rule. It is pure, needs no model or stub, and is the part of the task the audit doesn't already supply. The audit checks that a file exists. Names must also check that it lies inside the folder.

**Then the minimum to make it pass:**
- `ops/names/__init__.py`: a docstring starting `Pure:`, plus the shared constants `MODEL = "sonnet"` and the report path `NAMES.md`. This mirrors `ops/audit/__init__.py`.
- `ops/names/findings.py`: a `Pure:` module. It holds the `Finding` shape (`file`, `name`, `taken_for`, `better_name`, `quote`), the output shape, and `reason_refused`. Only the folder rule goes in at first. The "name occurs in the file" rule waits for test 2.

Then repeat for tests 2 and 3. `get_findings` and `collapse_whitespace` could be imported from `ops/audit/findings.py` rather than copied, under the repo's DRY rule. That needs a decision: audit's `Finding` is a different shape, and two modules may not each own the same helper.

**Created later, each driven by its own failing test:**
- `ops/names/report.py`: `Pure:`. It holds `ReportData`, `commit_message` and the counts. The commit message is "N kept, M left out". It will probably need a `Commit` type that the audit's `"audit"` type doesn't cover. I'd check `core/commit.py` before assuming one exists.
- `ops/names/report.md.j2`: the template. It only places values and loops, and the model's name suggestions are escaped when the data is built.
- `ops/names/instruction.md`: the model's instruction. A guard test like the audit's is needed so an empty file can't pass.
- `ops/names/ask.py`: `Effects:`. It calls `llm.generate(..., model=MODEL, may_read_files=True, max_turns=60, check=...)`.
- `ops/names/run.py`: `run(this)` as a composed method of steps, last line `return execution.Succeeded(message=...)`. It is written last because it is only the list of steps whose parts the earlier tests have already pinned down.

**The test file is the only file that changes in step one**, together with the two new modules above. Nothing existing is edited, and nothing under `runs/` or `requests/` is touched.

**Before any commit** the brief requires the three checks, run separately from the commit: `pytest`, `tools/test_tools.py` and `mypy`. It also requires the second reading and `tools/push.py`.
