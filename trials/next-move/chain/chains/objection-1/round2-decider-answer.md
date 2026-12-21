---
label: round2-decider
attempt: 1
turns: 15
cost_usd: 0.09270029999999999
status: success
---
**Next move: add the shared `core` text facade first, in the same change, and have audit use it before names exists.**

1. **`core/_text.py`** (`Pure:`). It holds `file_text(files, path)`, `collapse_whitespace(s)` and `quote_in_file(files, path, quote)`. The last one takes plain arguments instead of audit's `Finding`, so both operations can call it. The bodies move over from `ops/audit/findings.py:69-81`.
2. **`core/text.py`**. This is a facade that only re-exports, with `__all__ = ["file_text", "collapse_whitespace", "quote_in_file"]`. `tests/test_layers.py` requires every name to have a user outside `core`, and audit and names are those users.
3. **`ARCHITECTURE.md`**. The facade list at line 223 and the per-name reasons need the new entries. A layers test checks that list.
4. **Tests first**. I'd write `tests/core/test_text.py`, moving the `file_text` assertion from `tests/ops/test_audit.py:97` there, and add a `quote_in_file` case. The facade test is the one that fails first.
5. **`ops/audit/findings.py` and `report.py`**. Delete the three local helpers and call `text.…` through the module. `tests/ops/test_audit.py` must stay green and unchanged apart from the moved assertion.

After that, build `ops/names` as in Move 1, importing `from core import text`.

**Why this order:** it removes the duplication before it exists, and the audit tests prove the restructure.

**Left over:** the kept/left-out counting works on each operation's own `CheckedFinding`, so it can't join the text facade. I'd name it as a remaining small repeat in the second reading, question 6, and not hide it.
