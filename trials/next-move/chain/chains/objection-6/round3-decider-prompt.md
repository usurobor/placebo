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

Move 2:
My next move is still not to write code. It is to change the plan so that `collapse_whitespace` is written once. The objection is right: CONVENTIONS.md says to say it once, and a report note doesn't fix a duplicate. First changes, before any names code: 1. **`core/_text.py`** (new, pure). It holds the whitespace-tolerant check, `quote_is_in(quote, text) -> bool`. It collapses runs of whitespace to one space and strips both strings, as `ops/audit/findings.py:80` does now. 2. **`core/text.py`** (new facade). It has the docstring `Pure:`, re-exports `quote_is_in` and sets `__all__`. I'd check how `tests/test_layers.py` lists modules before choosing the file name. 3. **`ARCHITECTURE.md`**: - Add the name to the "What `core` gives" list, with its two users and its reason. - Write the three answers: (1) neither the audit nor names can check a quotation against text without its own copy; (2) no, it is one pure call; (3) the audit's private check is removed, so 25 public names before and 26 after. - Update the "25 public names" count in the same section. 4. **`ops/audit/findings.py`**. `quotation_is_in_file` calls `text.quote_is_in`. `collapse_whitespace` stays there only if `ops/audit/report.py:69` still needs it for display. Otherwise I'd remove it. 5. **A test in `tests/core/`** for the new …

Objection: The proposal's stated goal is to write `collapse_whitespace` once. It doesn't do that. `ops/audit/report.py:69-70` still imports and calls `collapse_whitespace` to display the sentence and quote, so step 4's own condition ("stays only if report.py:69 still needs it") is met. After the move, `core/_text.py` would hold a whitespace-collapse `re.sub(r"\s+", " ", s).strip()` inside `quote_is_in`. `ops/audit/findings.py:80` would hold the same collapse …
Instead, expose the collapse itself from `core`, for example as `core.text.collapse_whitespace`. Make `quote_is_in` a thin use of it, or skip it and let each caller write `collapse(q) in collapse(t)`. Delete the audit's private copy and point `report.py` and `findings.py` at the core one. Then there is one implementation, and the public-name count and the three ARCHITECTURE.md answers should be …

What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each. Keep it under 200 words.
