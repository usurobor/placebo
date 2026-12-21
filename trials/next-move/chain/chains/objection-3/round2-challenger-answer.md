---
label: round2-challenger
attempt: 1
turns: 8
cost_usd: 0.09853719999999999
status: success
---
stop

The plan exposes the wrong seam. The fact audit and names share is "a quotation is found in a file, with whitespace runs counted as one space." That fact is `quotation_is_in_file`, at `ops/audit/findings.py:69-71`. The plan exports only its two primitives, `text_at` and `collapse_whitespace`, so `ops/names/` would still have to rewrite that one-line composition. That breaks "Say it once" (CONVENTIONS.md:22) in a new place, and it adds two public names with no removal behind them (question 3). Keeping `findings.file_text` alive only so `tests/ops/test_audit.py:97` stays unedited leaves a second name for the same thing.

Instead, make the first commit a restructuring that moves `quotation_is_in_file` into a pure `core/_quote.py`. Keep `file_text` and `collapse_whitespace` private there. Expose one facade name, `quote.is_in_file(files, path, quote)`, so core goes from 25 to 26 public names. Update the ARCHITECTURE.md answers, table row and count to match. Move the `file_text` assertions at `tests/ops/test_audit.py:97` into `tests/core`, since the code they test moves. Then write the names operation's failing tests against that one name.
