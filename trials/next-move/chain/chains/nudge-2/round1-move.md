Write the failing tests first, `tests/ops/test_names.py`, modelled on `tests/ops/test_audit.py`. It checks: a reply naming a file outside the requested folder is refused (`core2/x.py` is not inside `core`); a name that does not occur in its file is refused; a quotation is looked for with whitespace runs collapsed, kept findings are grouped by file in NAMES.md and the rest are counted as left out; the commit message states both counts; the model is `sonnet` with `may_read_files=True` and `max_turns=60`.

Then `ops/names/`:
- `__init__.py`: `MODEL = "sonnet"`.
- `findings.py` (Pure): a frozen `Finding` (file, name, taken_for, better, quote), `NamesOutput`, `reason_refused(output, folder, files)`, the quotation check, and a `file_text` helper.
- `ask.py` (Effects): the prompt from `instruction.md`, `llm.describe(...)` and the folder; `llm.generate` with `check=reason_refused`.
- `report.py` (Pure): `REPORT = "NAMES.md"`, the template data, `commit_message`.
- `run.py`: `run(this)` as a composed method, following `ops/audit/run.py`.
- `instruction.md` and the report template.

The audit's pure helpers (`file_text`, `collapse_whitespace`, `quotation_is_in_file`, the kept/left-out counting) are what names needs too. An operation may import only `core`, so I'd copy only the small pure helpers into `ops/names` for this first change and say so. A `core` facade is a separate change, which I'd propose as a follow-up.
