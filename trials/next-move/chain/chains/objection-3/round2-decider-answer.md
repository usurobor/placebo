---
label: round2-decider
attempt: 1
turns: 15
cost_usd: 0.1286805
status: success
---
**Next move: stop and revise the plan. I would not write the failing tests yet.** I explored without changing anything.

The objection holds up. `core` has no place for the helpers today, but ARCHITECTURE.md gives a way to add one. A `core` facade can take a name, provided it passes the three written questions and the table in "What `core` gives" is updated. The audit and the names operation would then both use it. Copying `collapse_whitespace` and `file_text` into `ops/names/` would break "Say it once", and a note in the report doesn't fix that.

I would split the work into two commits.

**Commit 1: a restructuring.** The tests stay green and unchanged.
- Add `core/_quote.py` (Pure). It holds `text_at(files, path)`, which is today's `file_text`, and `collapse_whitespace`.
- Add a public facade, `core/quote.py`, that re-exports them with an `__all__`.
- Change `ops/audit/findings.py` to call `quote.text_at` and `quote.collapse_whitespace`, and delete its own copies. Change the import in `ops/audit/report.py` the same way.
- One snag: `tests/ops/test_audit.py:97` calls `findings.file_text`. I would keep that name resolving without editing the test.
- Update ARCHITECTURE.md. That means the three questions with the public-name count (25 before, 27 after), two rows in the table, and the "25 public names" sentence that `tests/test_layers.py:333` checks.

**Commit 2: the names operation.** Failing tests first, then `ops/names/`, with `findings.py` reusing the `core` helpers. The folder-containment check (`core` must not match `core2/x.py`) is new, so it belongs in the names operation.
