You are reviewing a plan in this repository before any code is written. Read ops/eng/brief.md and the task in ops/names/ACCOUNT.md. Explore the repository as much as you need. Do not write any code and do not change any file.

Another engineer proposes this next move:

**Next move:** accept both objections. I'd make commit 1 a true extraction with `tests/ops/test_audit.py` unchanged, and I'd check mypy before writing anything.

**Check first (read-only):**
- Read `pyproject.toml` and `mypy.ini` for the mypy scope and `no_implicit_reexport`.
- Read `tests/test_layers.py` for the facade, count and answer checks.
- Read `ARCHITECTURE.md` for the table and the 25 count.

I haven't checked these yet, so the plan below depends on them.

**Commit 1: restructuring, no test edits**
- `core/_text.py` (Pure) holds `file_text` and `collapse_whitespace`, moved from `ops/audit/findings.py:74-81`.
- `core/text.py` is the facade, with `__all__` listing both names.
- `ops/audit/findings.py` imports them with `from core.text import file_text as file_text, collapse_whitespace as collapse_whitespace`. Under `--strict`, the `as` form is the explicit re-export, so `findings.file_text` at `tests/ops/test_audit.py:97` still resolves.
- `ops/audit/report.py` imports `collapse_whitespace` from `core.text`.
- `ARCHITECTURE.md` gets the table row, the count 25→27 and the three answers.
- The tests are run green before and after.

**Fallback:** if the re-export fails under mypy, I'd drop the extraction. Then `ops/names/findings.py` carries its own folder check and whitespace collapse, and the commit message says why.

**Commit 2:** `tests/ops/test_names.py` first, failing. Then `ops/names/` with its folder check, using `core.text`.

Should this move go ahead as written? Answer on the first line with exactly `go` or `stop`. Then give the single strongest reason. If `stop`, then say in two sentences what should be done instead.
