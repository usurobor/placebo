---
arm: METZ
n: 1
turns: 16
cost_usd: 0.1851082
status: success
---
**What Sandi Metz would do first: write a test for the smallest pure rule, and make no operation folder yet.** She works from the outside in. She lets a test say what a message should be before any class exists, and she tests the messages an object receives, not how it is built inside. Here that means the quotation rule, because it is pure and it is the part of the names operation that has an answer. Nothing has been written or changed so far.

**What I found**
- `ops/audit/` is the sibling to copy. `run` is a composed method (`ask_the_model`, `get_findings`, `render_report`, `update_audit_file`, then `return execution.Succeeded(...)`), with `ask.py`, `findings.py`, `report.py`, `instruction.md` and `report.md.j2` beside it.
- `ops/names/` holds only `ACCOUNT.md`. It has no `__init__.py`.
- CONVENTIONS says a failing test comes first for new behaviour, and that one change should do one thing.

**Why start with the quotation rule**
- Nearly all of the names operation differs from the audit in two places: the model's reply form, and which findings are refused.
- Finding the quotation, with whitespace runs counted as one space, is the part with a crisp contract.
- The audit already has `collapse_whitespace` and `quotation_is_in_file` in `ops/audit/findings.py`. Operations may not import each other, because import-linter forbids it. So the names operation needs its own copy, or a lift into `core`, which costs a new public name and the three written answers. I would take the copy first and flag the duplication in the second reading's DRY question. I would not widen `core` for it.

**Files in order**

1. **`tests/ops/test_names.py` (new).** It is written first, and it fails. It follows `tests/ops/test_audit.py`: a `THIS = execution.Execution(...)` with a small tree of `.py` files, and `llm.generate` replaced on its module. It holds these behaviours:
   - A reply naming a file outside the folder, or a name that is not in that file, is refused with a reason. This is the `check` handed to `generate`.
   - A quotation found in its file, with whitespace collapsed, is kept. Any other finding is counted as left out.
   - The report groups the kept findings by file.
   - The commit subject says "N kept, M left out".
   - `run` writes `NAMES.md` and returns `Succeeded`.
   - `llm.generate` is called with `model="sonnet"`, `may_read_files=True` and `max_turns=60`.
   - The model reads `this.request` as the folder, for example `core`.

2. **`ops/names/__init__.py` (new).** It holds `MODEL = "sonnet"`. The audit keeps this in its `__init__.py` because the report prints it.

3. **`ops/names/findings.py` (new, `Pure:`).**
   - `Finding` has `file`, `name`, `taken_for`, `better_name` and `quote`.
   - `NamesOutput` holds the findings, with an `example()`.
   - `reason_refused(output, files, folder)` refuses a file outside the folder, or a name that does not occur in its file.
   - `get_findings` returns checked findings, and `quotation_is_in_file` and `collapse_whitespace` come with it.
   - `reason_refused` and `get_findings` are the first things the tests call.

4. **`ops/names/report.py` (new, `Pure:`).**
   - `REPORT = "NAMES.md"`, `TEMPLATE = "report.md.j2"`.
   - A frozen `ReportData` shape and `report_data`, plus `commit_message`, built as the audit's are, with the counts kept and left out.
   - The commit's scope or type needs a decision. `CommitType` has no `names`, and adding one touches `core`. I would use `type="audit"` or `chore` with a `names` scope and ask the maintainer before adding a type.

5. **`ops/names/report.md.j2` (new).** It places values and loops over files only, and computes nothing.

6. **`ops/names/instruction.md` (new).** It says what a cold reader gets wrong: a name that, seen at one use, leads to a wrong statement of what it is or does. It asks for the file, the name, what it might be taken for, a better name and one quoted line. It is read from `this.own_files`.

7. **`ops/names/ask.py` (new, `Effects:`).** It has `INSTRUCTION` and `MAX_TURNS = 60`, an `ask_for_findings` that calls `llm.generate`, and a `prompt` that joins the instruction, `llm.describe(...)` and the folder. The folder's Python file paths could also go in the prompt, but I would leave that out until a test needs it.

8. **`ops/names/run.py` (new, `Effects:`).** It is the same shape as the audit's `run`, with no `if` and no constants. It has `ask_the_model`, which raises `execution.Fault`, `render_report` and `update_names_file`.

9. **Small edits outside the new folder, last, each pulled in by a failing check.**
   - `pyproject.toml`: the coverage `include`, the import-linter contracts that forbid operations importing each other, and the vulture whitelist for the template's field names (`when`, `left_out`, `by_file`).
   - `.github/workflows/tools.yml`: the duplicate-code path.
   - `ARCHITECTURE.md`: the table and the "Where things are" list. The prose still says "three operations", and `tests/test_layers.py` may compare it.
   - The same `pyproject.toml` and `ARCHITECTURE.md` files carry the audit's coverage and layer wiring, so I'd copy those entries, not invent them.

**Open points**
- `ACCOUNT.md` says Python files "of one folder", so I'd read `this.files` with the prefix and a `.py` suffix. A test should settle whether subfolders count. I read it as yes.
- I would not add a request file under `ops/names/requests/`. The brief says to do that only when the task asks for it.

Before committing, run `pytest`, `tools/test_tools.py` and `mypy`, each to its end and not joined to the commit. Then do the second reading in writing, and push with `tools/push.py`.
