---
arm: BECK
n: 6
turns: 19
cost_usd: 0.16088159999999999
status: success
---
**What Kent Beck would do first: write one failing test, and write no production code yet.** I'm reading "Kent Beck" as test-first. This repo also names his composed-method rule for `run`. CONVENTIONS.md says "A failing test comes first for new behaviour", and the brief says the checks must run to their end before any commit.

## What I found

- The audit operation, `ops/audit`, is the template for this one. It has `run.py` as a short list of steps, `ask.py` for the model call, and pure `findings.py` and `report.py` below them. It also has `instruction.md` and `report.md.j2`, which ship with the operation.
- `Execution.request` already carries the request's text, so `this.request` is the folder to read.
- The audit's tests use a stand-in `llm.generate` and a stand-in `files.write`. They assert the outcome first and the calls second.

## First file: `tests/ops/test_names.py` (new)

It copies the harness at the top of `tests/ops/test_audit.py`: the `THIS` execution, `answer()`, `stand_in()` and `written_by()`. Its first test is the smallest whole run:

- **Setup:** a tree with `core/a.py` containing a line such as `def get(x): ...`, and `this.request == "core"`. The stand-in model returns one finding whose quotation is in that file, and one whose quotation is not.
- **Assertions, outcome first:**
  - `run(THIS)` returns `Succeeded`, and the commit message says 1 finding kept and 1 left out.
  - The only file written is `NAMES.md`, and it holds the kept finding under `core/a.py`.
  - The left-out finding does not appear in `NAMES.md`.
- **Calls second:** `generate` was called with `model="sonnet"`, `may_read_files=True` and `max_turns=60`.

This test fails with an import error because `ops/names/run.py` doesn't exist. That is the red step. It also makes the spec's decisions concrete before any design exists.

I would write the refusal and quotation tests next, one at a time:

- A finding naming a file outside the folder is refused.
- A name that does not occur in its file is refused.
- A quotation is found with whitespace runs counted as one space.

## Files created or changed after the first test goes green

1. **`ops/names/__init__.py`** holds `MODEL = "sonnet"` and the folder constants, as `ops/audit/__init__.py` does.
2. **`ops/names/findings.py`** is `Pure:`. It holds:
   - the `Finding` shape: `file`, `name`, `taken_for`, `better_name`, `quote`;
   - a `NamesOutput` shape with an `example()` method;
   - `reason_refused`, which returns a reason string when a finding names a file outside the folder or a name absent from its file;
   - the quotation check and the checked-finding shape.
3. **`ops/names/report.py`** is `Pure:`. It holds a frozen `ReportData` shape and a function that builds it, with the kept and left-out counts and the findings grouped by file. It also holds `commit_message`.
4. **`ops/names/report.md.j2`** is the `NAMES.md` template. It places values and loops, and computes nothing.
5. **`ops/names/instruction.md`** is the instruction for the model, written as questions. The audit has a test that it isn't empty. I would add the same test.
6. **`ops/names/ask.py`** is `Effects:`. It calls `llm.generate` with `may_read_files=True` and `max_turns=60`, and passes `reason_refused` as the check.
7. **`ops/names/run.py`** holds `run(this)` as a composed method of steps: ask, check, render, write, return `Succeeded`.

## Open points

- **Commit type.** `CommitType` in `core/_commit.py:25` has no `names` type. The first test's commit-message assertion will force a choice: add `"names"` to that Literal, or reuse an existing type. I'd decide this when the test turns red and not guess now.
- **Test and tool changes.** `pyproject.toml` lists `ops/audit/*` in coverage and mypy, import-linter and pylint paths, and ignore-list entries. `tests/test_layers.py` and `tools/test_tools.py` may need to cover `ops/names` too.
- **The first test's data.** Most of what the test needs already exists in `test_audit.py`. The only new piece is the finding shape.
- **Request files.** I would not add one under `ops/names/requests/`. The brief says to add one only when the task says so.
