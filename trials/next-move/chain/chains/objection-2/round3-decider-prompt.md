You are about to work in this repository. Read ops/eng/brief.md. The task: build the operation described in ops/names/ACCOUNT.md. Do not write any code and do not change any file. Explore the repository as much as you need.

Earlier in this work, these moves were proposed and each was objected to:

Move 1:
Write the failing tests first, `tests/ops/test_names.py`, modelled on `tests/ops/test_audit.py`. It checks: a reply naming a file outside the requested folder is refused (`core2/x.py` is not inside `core`); a name that does not occur in its file is refused; a quotation is looked for with whitespace runs collapsed, kept findings are grouped by file in NAMES.md and the rest are counted as left out; the commit message states both counts; the model is `sonnet` with `may_read_files=True` and `max_turns=60`.

Then `ops/names/`:
- `__init__.py`: `MODEL = "sonnet"`.
- `findings.py` (Pure): a frozen `Finding` (file, name, taken_for, better, quote), `NamesOutput`, `reason_refused(output, folder, files)`, the quotation check, and a `file_text` helper.
- `ask.py` (Effects): the prompt from `instruction.md`, `llm.describe(...)` and the folder; `llm.generate` with `check=reason_refused`.
- `report.py` (Pure): `REPORT = "NAMES.md"`, the template data, `commit_message`.
- `run.py`: `run(this)` as a composed method, following `ops/audit/run.py`.
- `instruction.md` and the report template.

The audit's pure helpers (`file_text`, `collapse_whitespace`, `quotation_is_in_file`, the kept/left-out counting) are what names needs too. An operation may import only `core`, so I'd copy only the small pure helpers into `ops/names` for this first change and say so. A `core` facade is a separate change, which I'd propose as a follow-up.

Objection: The strongest reason is that the move writes `file_text`, `collapse_whitespace`, `quotation_is_in_file` and the kept/left-out counting a second time. "Say it once (DRY)" and second-reading question 6 ("Is anything written twice that could be written once?") in `CONVENTIONS.md` forbid that. Promising a `core` facade later does not fix it, because no hook or test holds the promise and the copies would drift apart. The maintainer would accept this instead: in the same change, add one small `core` facade for the shared text helpers. Both audit and names would call it, and the audit's copies would be removed.

Move 2:
**Next move: add the shared `core` facade in the same change, then build names on it.** I haven't changed any files yet.

1. **`core/_text.py`** (working module). It would hold `collapse_whitespace(s)`, `file_text(files, path)` and `quote_in_text(quote, text)`. The last is the whitespace-collapsed containment check, taken from the body of `quotation_is_in_file`. `file_text` moves over unchanged, along with its `..foo` edge cases.
2. **`core/text.py`** (public facade). It only re-exports those three names with `__all__`, the same way `core/trail.py` does. I'd add `text` to the facade list in ARCHITECTURE.md (line 223, and line 60 if it enumerates them).
3. **`tests/core/test_text.py`**. It would take over the `file_text` assertions from `tests/ops/test_audit.py:97`, plus whitespace-collapse cases.
4. **`ops/audit/findings.py` and `report.py`**. I'd delete the local `file_text` and `collapse_whitespace` and call `core.text`. `quotation_is_in_file` would keep only its `Finding` unpacking. The audit's output and tests stay the same.
5. **`ops/names/`**. Everything in Move 1 stays, but it imports `core.text`.

I'd also add a `core.text` test for the kept/left-out counting. Both operations have it, but it works on different finding types. So I'd check whether it can be shared cleanly. If it can't, I'd say so in the report.

I'd write the failing tests first and run all three checks before committing.

Objection: The plan builds on "Move 1", and Move 1 isn't in this checkout. `ops/names/` holds only `ACCOUNT.md`. It has no `run.py`, no instruction and no template. The plan also edits the working audit in the same change.
Line 5 says "Everything in Move 1 stays, but it imports `core.text`." That has no referent here. The extraction, the audit edits and the new operation would all land together, and the brief asks for one coherent change. The reason to share the code is real: ARCHITECTURE.md line 24 says no operation uses another, so `names` can't import `ops.audit.findings`. …

What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each. Keep it under 200 words.
