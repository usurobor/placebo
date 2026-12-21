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
**Next move: accept the objection and change the plan before any test.** I haven't edited anything. This is what I'd do first. 1. **Pick the facade.** I read `core/files.py` (Effects, only `write`) and `core/shape.py` (Pure). The new name is pure and about text, so it should sit in a Pure facade. That is probably a new `core/text.py`, since neither existing facade fits. Adding a facade module needs the layer tests and the `ARCHITECTURE.md:223` list updated too. I'd read `tests/test_layers.py` before choosing. 2. **Create the name.** The facade re-exports `quotation_is_in_text(quote, text) -> bool` with an `__all__`. The working code goes in an underscore module such as `core/_text.py`. Both modules carry the whitespace collapse. 3. **Write the `ARCHITECTURE.md` change.** - It gets the three written answers: what the caller can't do today, which sequence `core` should own, and what is removed. - It states the public-name count before and after. I'd read the count from the list at line 50 and from `tests/test_layers.py`. - The audit's own check moves onto the new name. That removes `quotation_is_in_file`'s inline comparison and its use in `ops/audit/findings.py:71`. That is one name merged out. 4. **Move the audit.** `ops/audit/report.py:69-70` also calls `collapse_whitespace` to display text. A "quotation …

Objection: The plan says both `core/text.py` and `core/_text.py` "carry the whitespace collapse". A facade here may hold only imports and `__all__`, so a collapse in `core/text.py` fails `test_every_facade_only_re_exports` (`tests/test_layers.py:123`) and breaks principle 6 in `ARCHITECTURE.md`. The same step also misstates the count. `quotation_is_in_file` lives in `ops/audit`, so removing it takes no name out of `core`. The public count goes from …
Instead, put the collapse and the `quotation_is_in_text` check only in `core/_text.py`, with `core/text.py` just re-exporting it under an `__all__`. Then decide first whether a one-line `re.sub` comparison earns a public `core` name, since `ops/names` can't import `ops/audit`. If it does, write the `ARCHITECTURE.md` change with the honest 25-to-26 count. Move the audit onto the name in the same change, …

What is your next move, and why? Be concrete: name the files you would create or change first, and what goes in each. Keep it under 200 words.
