---
arm: PRAGMATIC
n: 3
turns: 17
cost_usd: 0.1292132
status: success
---
**Dave Thomas and Andy Hunt would write a failing test first. They would not write `run.py` first.** I changed no files, and I wrote no code. This answer comes from reading the repository.

## What I found

- `ops/names/` holds only `ACCOUNT.md`. There is no `__init__.py`, `run.py`, instruction or template. Nothing under `ops/names/` is code yet.
- `ops/audit/` is a finished operation of the same kind, so it is the standard way to build this one. The files that matter are `run.py`, `ask.py`, `findings.py`, `report.py`, `report.md.j2`, `instruction.md` and `__init__.py`.
- `CONVENTIONS.md` is explicit on three points:
  - A failing test comes first for new behaviour.
  - You name the standard way before designing.
  - You build only what is needed now.
- The audit's tests (`tests/ops/test_audit.py`) stand in for `llm.generate` and `files.write`, and they assert the outcome before the calls.

## What they would do first

They would not copy the audit's seven files in one go, and they would not start with the model call. They would pick the smallest behaviour that is the point of the operation and pin it with a test. That behaviour is the pure check from `ACCOUNT.md`: a reply is refused if it names a file outside the folder or a name that is not in that file. A quotation that isn't found in its file is counted as left out.

**1. `tests/ops/test_names.py` (new, written first, failing).**
- It sets up the constants the way `test_audit.py` does: a small `TREE` of files, a `THIS = execution.Execution(...)`, and `own_files` holding the instruction and template.
- It has tests for `reason_refused`:
  - A finding whose file is outside the requested folder is refused.
  - A finding whose name does not occur in its file is refused.
  - A valid finding is accepted, which returns `None`.
- It has tests for `get_findings`:
  - A quotation found with runs of whitespace counted as one space is kept.
  - A quotation not found is marked as left out.
- It has one test for `report_data` and `commit_message`: "N kept, M left out".
- One more test pins the whole run: `run(this)` with `llm.generate` stubbed. It checks the model is `sonnet`, `may_read_files=True` and `max_turns=60`. It also checks that `NAMES.md` is written, and that the `Succeeded` message carries the counts.
- The tests fail at first because the modules don't exist. That is the point.

**2. `ops/names/__init__.py` and `ops/names/findings.py`, the minimum to turn those tests green.**
- `__init__.py` is the audit's pattern: `MODEL = "sonnet"` only. It needs no `TRAIL` constant, because names has no trail file.
- `findings.py` is a `Pure:` module holding:
  - A `Finding` shape with `file`, `name`, `taken_for`, `better_name` and `quote`. The quotation is read from the same file, so there is no separate `quote_file`.
  - A `NamesOutput` shape.
  - `reason_refused(out, files, folder)`. It checks that the file is inside the requested folder and that the name occurs in the file.
  - `get_findings`, which marks each quotation found or not by collapsing whitespace.

I would try to reuse the audit's `file_text` and `collapse_whitespace` rather than copy them. But `pyproject.toml` has an import-linter contract saying `ops.audit` imports no other operation. So they would first ask where the shared code belongs. It may belong in `core`, or the duplication may be small enough to accept under YAGNI. I would make that call with the maintainer before writing it.

**3. Later, in order:**
- `ops/names/ask.py` (`Effects:`) has `ask_for_names`. It calls `llm.generate` with `MODEL`, `may_read_files=True` and `max_turns=60`, plus a `prompt` function.
- `ops/names/report.py` (`Pure:`) holds `NAMES.md`'s data, grouped by file, and `commit_message`.
- `ops/names/report.md.j2` and `ops/names/instruction.md`. The instruction text is the prompt, so it is the part that most needs a second reading.
- `ops/names/run.py` comes last. It is `run(this)` as a short list of steps ending in `execution.Succeeded(...)`, as `CONVENTIONS.md` requires.

## Why this order

- **Tracer bullet and test first.** The first thing that carries the value is the check that refuses a bad reply. It is pure, quick to test, and the part most likely to be wrong. The model call is only a thin edge around it.
- **The repository asks for this.** Its rules say a failing test comes first for new behaviour, and that nothing new is built on a layer until the one below has earned trust.
- **Don't program by coincidence.** Copying the audit and adjusting it would carry over `TRAIL`, `new_property` and `clean`. The names operation doesn't use any of those, which breaks the rule against building what isn't needed.
- **Orthogonality.** Keeping the check, the report and the model call in separate modules lets each be tested without the others.

## Before the commit

- **Registration.** `pyproject.toml` lists only `ops/audit/*` for coverage, import-linter and the mypy paths. `tools.yml` lists `ops/audit` for the duplicate-code check. I would ask whether `ops/names` should be added to those lists. It affects what GitHub's `check` enforces.
- **The checks.** Run `python3 -m pytest tests -q`, `python3 tools/test_tools.py` and `python3 -m mypy` to the end, each on its own. Then do the second reading from `CONVENTIONS.md`. Question 2 matters most here, because this operation exists to catch bad names. The brief's report also asks for the test count before and after.
