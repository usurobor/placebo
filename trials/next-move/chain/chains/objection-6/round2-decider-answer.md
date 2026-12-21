---
label: round2-decider
attempt: 1
turns: 9
cost_usd: 0.0508097
status: success
---
My next move is still not to write code. It is to change the plan so that `collapse_whitespace` is written once. The objection is right: CONVENTIONS.md says to say it once, and a report note doesn't fix a duplicate.

First changes, before any names code:

1. **`core/_text.py`** (new, pure). It holds the whitespace-tolerant check, `quote_is_in(quote, text) -> bool`. It collapses runs of whitespace to one space and strips both strings, as `ops/audit/findings.py:80` does now.
2. **`core/text.py`** (new facade). It has the docstring `Pure:`, re-exports `quote_is_in` and sets `__all__`. I'd check how `tests/test_layers.py` lists modules before choosing the file name.
3. **`ARCHITECTURE.md`**:
   - Add the name to the "What `core` gives" list, with its two users and its reason.
   - Write the three answers: (1) neither the audit nor names can check a quotation against text without its own copy; (2) no, it is one pure call; (3) the audit's private check is removed, so 25 public names before and 26 after.
   - Update the "25 public names" count in the same section.
4. **`ops/audit/findings.py`**. `quotation_is_in_file` calls `text.quote_is_in`. `collapse_whitespace` stays there only if `ops/audit/report.py:69` still needs it for display. Otherwise I'd remove it.
5. **A test in `tests/core/`** for the new name, written before the move. The existing audit tests must still pass.

After that I'd write the names tests and the operation as planned, with `findings.py` using `text.quote_is_in`.
