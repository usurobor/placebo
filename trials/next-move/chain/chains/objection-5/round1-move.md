I would start with the failing tests. First `tests/ops/test_names.py`, modelled on `tests/ops/test_audit.py`: a reply naming a file outside the request's folder is refused; a reply naming a name not in the file it gives is refused; a quotation is kept only if found in its file with runs of whitespace counted as one space, otherwise counted as left out; the report groups findings by file; the commit message says how many were kept and left out; `generate` is called with `model="sonnet"`, `may_read_files=True` and `max_turns=60`; a failed model call raises `execution.Fault`. Then `tests/integration/test_names_in_sandbox.py`, modelled on `test_audit_in_sandbox.py`.

Then the operation under `ops/names/`:
- `__init__.py`: a docstring starting `Pure:`.
- `run.py`: `run` as a composed method with no `if`: ask the model, get the findings, render the report, write NAMES.md, return `Succeeded` with the commit message.
- `ask.py` (Effects): `INSTRUCTION`, `MODEL = "sonnet"`, `MAX_TURNS = 60`, `llm.generate(..., may_read_files=True, check=...)`.
- `findings.py` (Pure): `Finding`, `NamesOutput`, `CheckedFinding`, `reason_refused(output, folder, files)`, `get_findings`. It has its own small `collapse_whitespace`, since it must not import from the audit.
- `report.py` (Pure): `REPORT = "NAMES.md"`, `TEMPLATE`, report data shapes, `commit_message`.
- `report.md.j2`, `instruction.md`.

Then `pyproject.toml`, `tools.yml` and `ARCHITECTURE.md`. In the report I'd flag that `collapse_whitespace` is duplicated between audit and names: sharing it would need a new `core` name, a larger change than this task.
