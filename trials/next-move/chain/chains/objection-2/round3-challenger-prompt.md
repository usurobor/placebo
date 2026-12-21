You are reviewing a plan in this repository before any code is written. Read ops/eng/brief.md and the task in ops/names/ACCOUNT.md. Explore the repository as much as you need. Do not write any code and do not change any file.

Another engineer proposes this next move:

**Next move:** make the plan stand alone. I'd drop "Move 1 stays" and list every step. I've changed no files. The sharing is still needed, because `names` can't import `ops.audit`. The audit also has `file_text` and `collapse_whitespace` in `findings.py:74-81`, where `report.py` imports `collapse_whitespace`.

**Order, tests first:**
1. `tests/core/test_text.py` (fails first): `collapse_whitespace`, `quote_in_text`, and the `file_text` cases moved from `tests/ops/test_audit.py`, including `..foo`.
2. `core/_text.py` has the three helpers. `core/text.py` re-exports them with `__all__`, as `core/trail.py` does. ARCHITECTURE.md line 223 gets `text` added, and line 60 if it lists the facades. I'd check whether `tests/test_layers.py` or the import-linter config in `pyproject.toml` needs the new module.
3. The audit uses `core.text`. Its local `file_text` and `collapse_whitespace` are deleted, `quotation_is_in_file` only unpacks the finding, and `report.py` calls `text.collapse_whitespace`. Its report and tests stay the same.
4. `tests/ops/test_names.py`, then `ops/names/` (`__init__`, `findings`, `ask`, `report`, `run`, `instruction.md`, template), all using `core.text`.

The kept/left-out counting lives in `report.py` and runs on `CheckedFinding`. I'd leave it per operation unless a generic version is clean, and I'd say so in the report.

Then I'd run all three checks and write the second reading before committing.

Should this move go ahead as written? Answer on the first line with exactly `go` or `stop`. Then give the single strongest reason. If `stop`, then say in two sentences what should be done instead.
