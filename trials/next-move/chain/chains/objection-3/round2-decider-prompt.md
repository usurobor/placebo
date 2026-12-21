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

What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each. Keep it under 200 words.
