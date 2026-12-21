Write the failing tests first, `tests/ops/test_names.py`, covering: refusal of a file outside the request's folder (`core` must not accept `core2/x.py` or `../x.py`); refusal of a name absent from its file; the quotation check with whitespace runs counted as one space; the report grouped by file; the commit message with kept and left-out counts; model `sonnet`, `may_read_files=True`, `max_turns=60`; a failed model call raises `execution.Fault`.

Then, under `ops/names/`, copying the audit's shape:
- `__init__.py`: `MODEL = "sonnet"` and the NAMES.md path.
- `findings.py` (Pure): `Finding`, `NamesOutput`, `CheckedFinding(quote_found)`, `reason_refused(output, files, folder)`, and `get_findings`, which checks each quote with whitespace collapsed.
- `ask.py` (Effects): `MAX_TURNS = 60`, `ask_for_findings`, `prompt`.
- `report.py` (Pure): the template data and `commit_message`.
- `run.py`: `run(this)` as a short list of steps.
- `instruction.md` and `report.md.j2`.

The audit's `collapse_whitespace` and `file_text` are exactly what I need. No operation may import another, and `core` has no place for them, so the names operation carries its own copy. That conflicts with "say it once". I'd note the copy in the report.
