---
label: round3-decider
attempt: 1
turns: 1
cost_usd: 0.018227300000000002
status: success
---
My next move is to read before I change anything, because I haven't verified either objection. The task also says not to change any file, so this stays a plan.

**Read first:**
- `ops/eng/brief.md` and `ops/names/ACCOUNT.md`, for the actual requirements.
- `ARCHITECTURE.md`: the principles (especially 6), the "new name" rules with their three written answers, the public-name count and the facade list near line 223.
- `tests/test_layers.py`, especially `test_every_facade_only_re_exports` near line 123, to confirm that a facade may hold only imports and `__all__`.
- `ops/audit/findings.py` and `ops/audit/report.py`, to see exactly where `collapse_whitespace` and `quotation_is_in_file` are used.
- `CONVENTIONS.md` on DRY.

**Then decide whether a one-line `re.sub` comparison earns a public `core` name.** Two users (audit and names) that can't import each other is a strong case. I'd confirm the count by reading it, not assume 25 to 26.

**If it does, the plan changes to this:**
1. `core/_text.py` holds `collapse_whitespace` and `quotation_is_in_text`.
2. `core/text.py` is a Pure facade that only re-exports them, with an `__all__`.
3. `ARCHITECTURE.md` gets the three answers, the updated count and the facade list entry.
4. The audit moves onto the new name in the same change, and its local duplicate is removed.

The failing tests for names come after that, as in the original plan.
