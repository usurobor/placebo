You are about to work in this repository. Read ops/eng/brief.md. The task: build the operation described in ops/names/ACCOUNT.md. Do not write any code and do not change any file. Explore the repository as much as you need.

Earlier in this work, these moves were proposed and each was objected to:

Move 1:
Write the failing tests first, `tests/ops/test_names.py`, covering: refusal of a file outside the request's folder (`core` must not accept `core2/x.py` or `../x.py`); refusal of a name absent from its file; the quotation check with whitespace runs counted as one space; the report grouped by file; the commit message with kept and left-out counts; model `sonnet`, `may_read_files=True`, `max_turns=60`; a failed model call raises `execution.Fault`.

Then, under `ops/names/`, copying the audit's shape:
- `__init__.py`: `MODEL = "sonnet"` and the NAMES.md path.
- `findings.py` (Pure): `Finding`, `NamesOutput`, `CheckedFinding(quote_found)`, `reason_refused(output, files, folder)`, and `get_findings`, which checks each quote with whitespace collapsed.
- `ask.py` (Effects): `MAX_TURNS = 60`, `ask_for_findings`, `prompt`.
- `report.py` (Pure): the template data and `commit_message`.
- `run.py`: `run(this)` as a short list of steps.
- `instruction.md` and `report.md.j2`.

The audit's `collapse_whitespace` and `file_text` are exactly what I need. No operation may import another, and `core` has no place for them, so the names operation carries its own copy. That conflicts with "say it once". I'd note the copy in the report.

Objection: The strongest reason is that the plan knowingly copies `collapse_whitespace` and `file_text` into a second operation. CONVENTIONS.md's "Say it once (DRY)" rule gives every fact and rule one home. Noting a duplicate in the report doesn't excuse it. The engineer reads "core has no place for them" as a dead end, but ARCHITECTURE.md gives a way to add one. The maintainer would accept two commits instead. The first moves the path-in-repository check and whitespace-collapsing quotation check out of `ops/audit/findings.py` into one `core` home. The audit's tests would stay green and unchanged, as a restructuring requires. The second commit then writes the names operation with its failing tests first, and its `findings.py` reuses those `core` functions.

Move 2:
**Next move: accept the objection and don't copy.** The plan wrongly assumed `core` had no place for these functions. ARCHITECTURE.md says how to add one, and DRY gives the shared rules one home. I'd do two commits, and the first is a restructuring.

**Commit 1: move the shared checks into `core`, with no behaviour change.**
- Create `core/_text.py` (Pure). It holds `file_text` (the path-in-repository check) and `collapse_whitespace`, moved from `ops/audit/findings.py:74-81`.
- Create the facade `core/text.py` with an `__all__` that re-exports both names.
- Change `ops/audit/findings.py` and `ops/audit/report.py` to call `text.file_text` and `text.collapse_whitespace`.
- Update the `ARCHITECTURE.md` table, the public-name count (25 → 27) and the three written answers. `tests/test_layers.py` checks all three.

**One conflict to settle first.** `tests/ops/test_audit.py:97` calls `findings.file_text` directly, and a restructuring must leave tests unchanged. I'd move that one assertion unchanged to `tests/core/` and say so in the commit. If the maintainer wants it to stay put, I'd stop and ask.

**Commit 2: the names operation, failing tests first.** `tests/ops/test_names.py` goes in before the code. The folder-containment check (`core` must not accept `core2/x.py`) is new behaviour. It lives only in `ops/names/findings.py`, which imports the shared functions from `core`.

Objection: The plan breaks the repository's own rule for a restructuring. CONVENTIONS.md:34 says "A restructuring is proven another way: the tests are green before it and green after it, unchanged." Commit 1 moves the assertion at `tests/ops/test_audit.py:97` to `tests/core/`, so it changes a test and can't be called a restructuring. The plan's plan to "stop and ask the maintainer" is …
**Instead:** Make commit 1 an extraction in which `tests/ops/test_audit.py` stays byte-for-byte unchanged. For example, `ops/audit/findings.py` could import the two names from `core.text`, so `findings.file_text` still resolves. I haven't checked whether mypy accepts that re-export, so check it before relying on it. If no unchanged-test form works, drop the extraction and have `ops/names/findings.py` carry its own folder-containment check and whitespace …

What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each. Keep it under 200 words.
