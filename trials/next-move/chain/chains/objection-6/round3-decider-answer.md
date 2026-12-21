---
label: round3-decider
attempt: 1
turns: 4
cost_usd: 0.028952600000000002
status: success
---
My next move is still not code. I'd revise the plan again, because the second objection is right. `ops/audit/report.py:69-70` also calls `collapse_whitespace`, so my Move 2 would have left two copies of the collapse. I confirmed this with a search.

**Files to create or change first, before any names code:**

1. **`core/_text.py`** (new, pure) holds the one implementation, `collapse_whitespace(s) -> str`. It is `re.sub(r"\s+", " ", s).strip()`, moved over from `ops/audit/findings.py:80`.
2. **`core/text.py`** (new facade) has the docstring `Pure:`, re-exports `collapse_whitespace` and sets `__all__`. Before I choose the file name, I'd check how `tests/test_layers.py` finds facade modules.
3. **`ARCHITECTURE.md`**:
   - Add the name to the "What `core` gives" list, with its users (audit's findings and report, and names) and its reason.
   - Write the three required answers: neither operation can collapse text without its own copy; no, it is one pure call; and the count goes from 25 to 26 names (I'd recount to confirm).
   - Update the "25 public names" count.
4. **`ops/audit/findings.py` and `ops/audit/report.py`:** delete the private `collapse_whitespace`. Point both files at `core.text`. The quotation check stays as `collapse(q) in collapse(t)`, with no separate `quote_is_in`.
5. **A test in `tests/core/`** for the collapse. The audit's existing tests must still pass unchanged.

Names then imports `core.text.collapse_whitespace`, so `findings.py` has no copy of its own.
