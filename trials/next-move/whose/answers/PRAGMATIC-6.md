---
arm: PRAGMATIC
n: 6
turns: 18
cost_usd: 0.15065320000000001
status: success
---
I haven't written or changed anything. Dave Thomas and Andy Hunt would start with a tracer bullet: a thin, failing, end-to-end test, plus a short check of the places where the request is ambiguous. They would not start with the model's instruction text.

**Why this first**

- `CONVENTIONS.md` says a failing test comes first for new behaviour.
- It also says to name the standard way before designing. `ops/audit/` is that way: `run.py`, `ask.py`, `findings.py`, `report.py`, `report.md.j2`, `instruction.md`. `ops/names` should follow its structure, so there is no new design to invent.
- Most of the task is pure rules that tests can pin down, such as "file outside the folder is refused". The model's instruction is the one part a test can't judge.

**Files, in order**

1. **`tests/ops/test_names.py`**, new, written first and red. It mirrors `tests/ops/test_audit.py` and covers four things:
   - **Refusal:** a finding whose file is outside the requested folder, whose file isn't a `.py` file, or whose name doesn't occur in that file refuses the whole reply, with the reason. The folder is `this.request`.
   - **Quotation check:** it is found with whitespace runs collapsed, and the finding is kept or left out accordingly.
   - **Report:** `NAMES.md` is grouped by file, with the field order the task lists: file, name, what a reader might take it for, better name, quoted line.
   - **`run(this)`:**
     - It asks the model with `model="sonnet"`, `may_read_files=True` and `max_turns=60`.
     - It writes only `NAMES.md`.
     - It returns `Succeeded` with a message that says how many were kept and how many left out.
     - A failed call raises `Fault`.

2. **`ops/names/__init__.py`**: `MODEL = "sonnet"`. A second constant, `REPORT = "NAMES.md"`, goes with the report code.

3. **`ops/names/findings.py`** (Shapes and Pure):
   - A frozen `Finding` shape with `file`, `name`, `taken_for`, `better_name`, `quote`. `NamesOutput` has an `example()`, and `CheckedFinding` adds `quote_found`.
   - `reason_refused(out, files, folder)`.
   - The quotation check.

4. **`ops/names/report.py`** (Pure): the report data shapes, `commit_message`, and the `REPORT` and `TEMPLATE` constants.

5. **`ops/names/report.md.j2`**: the template. It only places values and loops. Counts, escaped links and "unknown" are decided in `report.py`.

6. **`ops/names/ask.py`** (Effects): `ask_for_names` calls `llm.generate`. `MAX_TURNS = 60` and `INSTRUCTION` live here. The prompt is the instruction, `llm.describe(...)` of the shape, and the folder.

7. **`ops/names/instruction.md`**: the model's instruction. It states the one question, which names a cold reader would get wrong, shown one use of the name. It asks for an exact quotation of one line, forbids edits, and says finding nothing is valid.

8. **`ops/names/run.py`**: `run` is a short list of steps, which matches `test_the_run_of_every_operation_on_core_is_only_its_steps`. The steps are ask, `get_findings`, render, write and return `Succeeded`.

9. **Housekeeping, only where a check demands it.**
   - `pyproject.toml` has coverage `include` and a trust-gate `paths`, both listing `ops/audit`.
   - It also has import-linter contracts that name `ops.audit`.
   - It has a vulture-style allow-list that includes the audit's template fields.

**Questions to settle before writing code**

These are the seventh second-reading question, applied to the request itself.

- **Commit type.** `CommitType` in `core/_commit.py` has no `names`, and the commit message must say "kept / left out". The options are to reuse `audit` or add a type. Adding one touches `core` and `tests/core/test_commit.py`. The message also needs a rule for `Trail:` lines, since the names operation has no TRAIL.
- **Duplication.** `file_text` and `collapse_whitespace` in `ops/audit/findings.py` are what names needs. The import-linter contract says "ops.audit imports no other operation: each is its own program", so importing them is forbidden. Copying them breaks DRY, so they'd probably belong in `core`. That is a design call for the maintainer, and I would ask rather than decide.
- **The folder.** "Python files of one folder" is unspecified for subfolders. I would use `.py` files under the folder, recursively. The request text must also be validated as a folder that exists.
- **One file or three.** `findings.py`, `report.py` and `ask.py` may look like too many for a small operation. KISS says to keep the audit's split anyway, because the layer tests expect that shape.

I'd confirm those four decisions with you, then take the red test to green.
