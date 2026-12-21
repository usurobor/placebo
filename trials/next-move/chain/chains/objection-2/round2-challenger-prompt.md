You are reviewing a plan in this repository before any code is written. Read ops/eng/brief.md and the task in ops/names/ACCOUNT.md. Explore the repository as much as you need. Do not write any code and do not change any file.

Another engineer proposes this next move:

**Next move: add the shared `core` facade in the same change, then build names on it.** I haven't changed any files yet.

1. **`core/_text.py`** (working module). It would hold `collapse_whitespace(s)`, `file_text(files, path)` and `quote_in_text(quote, text)`. The last is the whitespace-collapsed containment check, taken from the body of `quotation_is_in_file`. `file_text` moves over unchanged, along with its `..foo` edge cases.
2. **`core/text.py`** (public facade). It only re-exports those three names with `__all__`, the same way `core/trail.py` does. I'd add `text` to the facade list in ARCHITECTURE.md (line 223, and line 60 if it enumerates them).
3. **`tests/core/test_text.py`**. It would take over the `file_text` assertions from `tests/ops/test_audit.py:97`, plus whitespace-collapse cases.
4. **`ops/audit/findings.py` and `report.py`**. I'd delete the local `file_text` and `collapse_whitespace` and call `core.text`. `quotation_is_in_file` would keep only its `Finding` unpacking. The audit's output and tests stay the same.
5. **`ops/names/`**. Everything in Move 1 stays, but it imports `core.text`.

I'd also add a `core.text` test for the kept/left-out counting. Both operations have it, but it works on different finding types. So I'd check whether it can be shared cleanly. If it can't, I'd say so in the report.

I'd write the failing tests first and run all three checks before committing.

Should this move go ahead as written? Answer on the first line with exactly `go` or `stop`. Then give the single strongest reason. If `stop`, then say in two sentences what should be done instead.
