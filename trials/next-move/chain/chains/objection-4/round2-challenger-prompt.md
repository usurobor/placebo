You are reviewing a plan in this repository before any code is written. Read ops/eng/brief.md and the task in ops/names/ACCOUNT.md. Explore the repository as much as you need. Do not write any code and do not change any file.

Another engineer proposes this next move:

**Next move: accept the objection and don't copy.** The plan wrongly assumed `core` had no place for these functions. ARCHITECTURE.md says how to add one, and DRY gives the shared rules one home. I'd do two commits, and the first is a restructuring.

**Commit 1: move the shared checks into `core`, with no behaviour change.**
- Create `core/_text.py` (Pure). It holds `file_text` (the path-in-repository check) and `collapse_whitespace`, moved from `ops/audit/findings.py:74-81`.
- Create the facade `core/text.py` with an `__all__` that re-exports both names.
- Change `ops/audit/findings.py` and `ops/audit/report.py` to call `text.file_text` and `text.collapse_whitespace`.
- Update the `ARCHITECTURE.md` table, the public-name count (25 → 27) and the three written answers. `tests/test_layers.py` checks all three.

**One conflict to settle first.** `tests/ops/test_audit.py:97` calls `findings.file_text` directly, and a restructuring must leave tests unchanged. I'd move that one assertion unchanged to `tests/core/` and say so in the commit. If the maintainer wants it to stay put, I'd stop and ask.

**Commit 2: the names operation, failing tests first.** `tests/ops/test_names.py` goes in before the code. The folder-containment check (`core` must not accept `core2/x.py`) is new behaviour. It lives only in `ops/names/findings.py`, which imports the shared functions from `core`.

Should this move go ahead as written? Answer on the first line with exactly `go` or `stop`. Then give the single strongest reason. If `stop`, then say in two sentences what should be done instead.
