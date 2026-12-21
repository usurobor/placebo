---
label: round3-challenger
attempt: 1
turns: 13
cost_usd: 0.1874944
status: success
---
stop

The plan's central step would fail a gated check, and the plan doesn't see it. `ops/audit/findings.py` would get `from core.text import file_text as file_text, collapse_whitespace as collapse_whitespace`. That is the `import x as x` form, which ruff's PLC0414 (useless-import-alias) flags. The PL rules are selected in `pyproject.toml`, and `ops/ruff.toml` extends that file without changing it. The only PLC0414 exemption is `"base/shape.py"` (`pyproject.toml:209`). The mypy half of the plan is sound. Strict mode includes `no_implicit_reexport`, and the `as` form does satisfy it. The `tests.*` override keeps `attr-defined` on, so `findings.file_text` at `tests/ops/test_audit.py:97` would resolve. But the plan says it will "check mypy" and leaves ruff out, so the "commit 1 is a pure extraction with no config edits" claim is wrong as written.

Other things the plan leaves out, each of which would break a check or a document:
- **Import-linter list:** `core._text` must be added to the private-module list in `pyproject.toml:121`. Until then, nothing stops `ops` importing it.
- **Re-export for one test:** Keeping `findings.file_text` alive exists only so one unchanged test passes. The better fix is to move that assertion to a `core/text` test, which is a test edit the plan has ruled out.
- **The 25→27 arithmetic:** It is right, but the sentence "core has 25 public names" and the table rows have to change together.

**What to do instead:** Pick one of two paths before writing anything.
1. Keep the extraction, but state in commit 1 that it touches `pyproject.toml` (a PLC0414 exemption for `ops/audit/findings.py` and `core._text` in the import-linter list). Move the `file_text` assertion into a new `tests/core` test, so no re-export is needed.
2. Or take the fallback now, since the folder check in `ops/names` isn't what `file_text` does anyway. Then `ops/names` keeps its own small helpers and `core` stays at 25 names.
