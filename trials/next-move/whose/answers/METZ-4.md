---
arm: METZ
n: 4
turns: 17
cost_usd: 0.198503
status: success
---
Sandi Metz would start with a failing test for the smallest message the new operation has to answer. That means a test, not `run.py`. I read the brief, ARCHITECTURE.md, CONVENTIONS.md, ACCOUNT.md and the audit with its tests. I changed nothing.

**What she would decide before writing anything**

- **Copy the audit's shape.** CONVENTIONS says to name the standard way first, and the audit is that way here: `run.py` as a composed method, `ask.py`, a pure `findings.py`, a pure `report.py`, plus `instruction.md` and a template.
- **Don't extract anything shared.** Operations may not import each other (`pyproject.toml:97`). The audit's `reason_refused`, `file_text` and `collapse_whitespace` are close to what names needs. A little duplication costs less than the wrong abstraction, and a shared module would be a new `core` name that must answer the three questions in ARCHITECTURE.md.
- **Test messages, not internals.** She would test what comes out of each public function and mock only at the boundaries `core` owns, `llm.generate` and `files.write`. That is how `tests/ops/test_audit.py` works.

**What she would create first**

1. `tests/ops/test_names.py`, written first, before any code, as a failing test.
   - It would start with the pure heart of ACCOUNT.md: the reply check, `reason_refused(output, files, folder)`.
   - The first behaviours are the two refusals in the spec. A finding naming a file outside the folder is refused. A finding whose name does not occur in that file is refused.
   - After that comes the whitespace-collapsed quotation lookup, which gives kept and left out.
   - It would follow `test_audit.py`: a small `TREE` dict, a `finding(**kw)` helper, and `THIS = execution.Execution(...)` with `request="core"`.

2. `ops/names/__init__.py`, the minimum needed for the test to import.
   - It would hold `MODEL = "sonnet"` and `MAX_TURNS = 60`, the two decisions ACCOUNT.md prices. It would not hold `MAX_TURNS` for long, since the audit keeps that in `ask.py` and "a constant lives in the module that uses it".
   - The docstring starts with `Pure:`, because `test_every_module_is_one_kind` requires the kind word.

3. `ops/names/findings.py` (`Pure:`), the code that makes test 1 pass and nothing more.
   - `Finding` has the fields the spec lists: `file`, `name`, `taken_for`, `better`, `quote`. These are Shapes with `Text`.
   - `NamesOutput` holds a tuple of findings.
   - `reason_refused` checks that the file is inside the folder and that the name occurs in it.
   - `get_findings` and `quotation_is_in_file` return the kept findings with a `quote_found` flag.
   - The folder comes from `this.request`, so the module can tell "inside the folder" from "outside" without knowing where it sits.

**What follows, each as its own red test and then green**

- `ops/names/report.py`: NAMES.md data grouped by file, `REPORT = "NAMES.md"`, and the commit message saying how many were kept and how many left out.
- `ops/names/report.md.j2` and `ops/names/instruction.md`: the report template and the model's instruction. The instruction needs a test like the audit's "has its questions" test, because an empty file once passed everything.
- `ops/names/ask.py` (`Effects:`): `llm.generate` with `may_read_files=True`, `MAX_TURNS = 60` and `check=` set to the refusal.
- `ops/names/run.py`: `run(this)` as the audit's five lines, with no `if`.
- A sandbox test, modelled on `tests/integration/test_audit_in_sandbox.py`.

**Files that would be touched after that, because the audit is hard-wired in them**

- `pyproject.toml`: the coverage `include` (line 50), the import-linter contracts (lines 97–114, 162) and the lint `paths` (line 235). The report-field allowlist at line 243 may need extending too.
- `.github/workflows/tools.yml`: the pylint paths.
- `tests/test_layers.py`: check whether it lists operations.

**Open questions the second reading would have to answer**

- ACCOUNT.md says the commit "says how many were kept and how many left out". The audit's `commit_message` also takes `Trail:` lines from TRAIL.md properties. Names has no properties, so I would first check which commit types and scopes `core/_commit.py` accepts, since a `names` type may need adding.
- The audit has no folder check, so "a reply that names a file outside that folder" is new logic. I would define whether "inside the folder" includes subfolders and non-`.py` files, with a test for each.
