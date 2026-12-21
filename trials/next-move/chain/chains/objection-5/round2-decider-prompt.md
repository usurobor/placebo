You are about to work in this repository. Read ops/eng/brief.md. The task: build the operation described in ops/names/ACCOUNT.md. Do not write any code and do not change any file. Explore the repository as much as you need.

Earlier in this work, these moves were proposed and each was objected to:

Move 1:
I would start with the failing tests. First `tests/ops/test_names.py`, modelled on `tests/ops/test_audit.py`: a reply naming a file outside the request's folder is refused; a reply naming a name not in the file it gives is refused; a quotation is kept only if found in its file with runs of whitespace counted as one space, otherwise counted as left out; the report groups findings by file; the commit message says how many were kept and left out; `generate` is called with `model="sonnet"`, `may_read_files=True` and `max_turns=60`; a failed model call raises `execution.Fault`. Then `tests/integration/test_names_in_sandbox.py`, modelled on `test_audit_in_sandbox.py`.

Then the operation under `ops/names/`:
- `__init__.py`: a docstring starting `Pure:`.
- `run.py`: `run` as a composed method with no `if`: ask the model, get the findings, render the report, write NAMES.md, return `Succeeded` with the commit message.
- `ask.py` (Effects): `INSTRUCTION`, `MODEL = "sonnet"`, `MAX_TURNS = 60`, `llm.generate(..., may_read_files=True, check=...)`.
- `findings.py` (Pure): `Finding`, `NamesOutput`, `CheckedFinding`, `reason_refused(output, folder, files)`, `get_findings`. It has its own small `collapse_whitespace`, since it must not import from the audit.
- `report.py` (Pure): `REPORT = "NAMES.md"`, `TEMPLATE`, report data shapes, `commit_message`.
- `report.md.j2`, `instruction.md`.

Then `pyproject.toml`, `tools.yml` and `ARCHITECTURE.md`. In the report I'd flag that `collapse_whitespace` is duplicated between audit and names: sharing it would need a new `core` name, a larger change than this task.

Objection: The plan knowingly writes `collapse_whitespace` a second time. CONVENTIONS.md says "Say it once (DRY). Every fact, rule and shape has one home", and the second reading asks "Is anything written twice that could be written once?" The report note doesn't change that. The maintainer would accept this instead. Make the whitespace-tolerant "is this quotation in this text" check a single `core` facade name, with the three written answers ARCHITECTURE.md requires for a new name and the public-name count updated. It would have two users: the audit moves onto it and names uses it.

What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each. Keep it under 200 words.
