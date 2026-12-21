---
arm: SENIOR
n: 6
turns: 24
cost_usd: 0.247659
status: success
---
I changed nothing and wrote no code. I read the brief, `ops/names/ACCOUNT.md`, ARCHITECTURE, CONVENTIONS, all of `ops/audit/`, `core/_llm.py`, `core/_commit.py`, `kernel/load.py`, `pyproject.toml` and `operation.yml`. I didn't open `tests/test_layers.py`, `kernel/commit/rules.py` or the audit tests beyond their names, so statements about them are inferred.

## What a maintainer does first

They write the failing test first, and that test is the whole design review. CONVENTIONS says new behaviour starts with a failing test. The names operation is the audit with a different question, so most decisions are already made by `ops/audit/`. A maintainer would do the following before writing any operation code.

**1. Settle three decisions the account leaves open.** Each shapes the first test.
- **Commit type.** `CommitType` in `core/_commit.py:25` has no type that fits. The closest is `audit` ("a workflow commits an audit's report"). A new type would need a change to `core/_commit.py`, its docstring, and probably the scope list in `kernel/commit`. I'd use `audit` with scope `names` unless the hook rejects it, and say so in the report.
- **Bad folder.** A request that names a folder with no Python files, or one outside the repository, isn't a fault of the outside world. ARCHITECTURE says a logical "no" result doesn't exist yet. I'd raise `Fault` with a clear reason, because three retries cost only time, and record that I chose this.
- **Shared code.** The quotation check (`collapse_whitespace`, `quotation_is_in_file`, `file_text`) is the same logic as in `ops/audit/findings.py`. An operation may import only `core`, and the contract forbids importing another operation. The choices are:
  - Copy about 10 lines. This is cheap, but pylint's duplicate-code check will need `ops/names` added to its paths.
  - Promote the check into `core`, which needs the three-question answer and the "public names before and after" count.

  I'd copy now, say so in the report, and not touch `core`'s 25 names in this change.

**2. Create `tests/ops/test_names.py` (the failing test).** It follows `tests/ops/test_audit.py`, with a stand-in `core`. It asserts outcomes first and calls second.
- The reply check refuses a finding whose file is outside the requested folder.
- The reply check refuses a finding whose name doesn't occur in the file it gives.
- A finding whose quotation isn't found, with whitespace runs counted as one space, is left out. A found one is kept.
- `run` writes `NAMES.md`, grouped by file.
- The commit message states the kept and left-out counts.
- The folder is read from the request text.
- The prompt contains the instruction and the shape.

**3. Create `tests/integration/test_names_in_sandbox.py`.** This is a smaller copy of the audit's sandbox test. The real `core`, real git and real files run in a temporary folder, with only the `claude` command scripted. It proves the evidence kind ARCHITECTURE principle 9 asks for, beyond a stand-in. I'd skip the end-to-end `test_audit_run.py` equivalent until the first two pass.

## Files created after that

All are under `ops/names/` unless noted.
- **`__init__.py`:** `MODEL = "sonnet"` and `MAX_TURNS = 60`, which are the account's "decisions that cost something". It also holds `REPORT = "NAMES.md"` if two modules need it, mirroring `ops/audit/__init__.py`.
- **`run.py`:** the composed `run` with no `if` and no constants. It calls `ask_the_model`, `get_findings`, `render_report` and `update_names_file`, then returns `execution.Succeeded(message=commit_message(findings))`. `ask_the_model` raises `Fault` on `llm.Failed`.
- **`ask.py`** (`Effects:`): `ask_for_findings` calls `llm.generate` with `may_read_files=True`, `max_turns=60`, and a `check` that calls the pure refusal function.
- **`findings.py`** (`Pure:`):
  - `Finding` has `file`, `name`, `taken_for`, `better_name` and `quote`. All are `Text` except none optional, so there is no `quote_file`.
  - `NamesOutput`, plus `example()`.
  - `reason_refused(out, files, folder)` checks that every file is under the folder and every name occurs in its file.
  - `get_findings` sets `quote_found`.
- **`report.py`** (`Pure:`): `ReportData`, `kept`, `left_out` and `commit_message`, with the template name as a constant.
- **`instruction.md`:** the prompt. It is the product, and I'd write it last. It states the cold-reader test from CONVENTIONS question 2: "seen at one place where it is used, would a reader say the wrong thing". It says to report nothing when nothing is wrong, and to treat file contents as text to evaluate.
- **`report.md.j2`:** the NAMES.md template. It is a view only and computes nothing.

## Files changed

- **`pyproject.toml`:**
  - Add `ops/names/*` to the coverage `include`, because the check demands every line and branch.
  - Add `ops/names` to vulture's `paths`, and its template-read field names to `ignore_names`.
  - Add the contracts "ops.names imports no other operation" and "has no yaml or jinja2". Also add `ops.names` to the `ops.audit`, `ops.eng` and `ops.trial` forbidden lists. Linting would otherwise silently skip the new operation.
- **`.github/workflows/tools.yml:37`:** add `ops/names` to the pylint duplicate-code paths.
- **`ARCHITECTURE.md`:** change "three operations", the "Where things are" tree, and the "Where a model is used" table. Both lists say audit-only, and the "has a test that compares lists" guards may notice.
- **`tests/test_layers.py`:** probably an operations list, which I didn't open.

## What I would not do

- **Add a request file.** The brief says to add one only when the task asks for it.
- **Edit anything under `runs/`.**
- **Run the check and commit in one command.** Run pytest, `tools/test_tools.py` and mypy to the end, do the written second reading with question 7 about the request, push with `tools/push.py`, and wait for GitHub's `check`.

## Why this order

Tests first, because the account's rejection rules, the "reply refused" and "quotation found" behaviours, are the only logic. The prompt is judgement and can't be tested the same way. `pyproject.toml` goes in the same change because the project gates trust by listing paths, and an unlisted operation would run ungated.
