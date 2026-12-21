---
arm: METZ
n: 3
turns: 16
cost_usd: 0.17560140000000002
status: success
---
Sandi Metz would start with a failing test that pins down the one rule the operation exists to enforce. She would not start with `run.py`, the prompt or the template. I read the brief, `ACCOUNT.md`, `ARCHITECTURE.md`, `CONVENTIONS.md`, the whole `ops/audit/` operation and the top of `tests/ops/test_audit.py`. I wrote and changed nothing.

## Why she'd start there

- **The audit is the template.** `names` is the audit with a different question and a different check. The audit's `run.py` is only a list of steps. Everything that can be wrong lives in the pure module below it, `findings.py`.
- **The refusal rule is the real behaviour.** For `names`, that is: a reply naming a file outside the folder, or a name that doesn't occur in the file it gives, is refused. After that, a quotation not found in its file is counted as left out. These rules are cheap to test as plain values in and a verdict out.
- **The conventions agree.** CONVENTIONS says a failing test comes first for new behaviour. A rejection is a value, so the check returns a reason or `None`. A test asserts the outcome first and the calls second. She would test messages received, not how `run` is wired.
- **`run.py` comes last.** It only composes steps, so once the pieces exist it is five lines.

## Files, in the order she'd touch them

1. **`tests/ops/test_names.py`** (new), modelled on `tests/ops/test_audit.py`. The first red tests, with a small `TREE` such as `{"core/a.py": "def f(x): ...", "ops/b.py": "..."}`:
   - A finding whose file is inside the requested folder, with a name that occurs in that file, is accepted (`None`).
   - A file outside the folder is refused, including `core2/x.py` for the request `core` (the prefix has to be `core/`, not `core`), `../x.py` and absolute paths.
   - A name that doesn't occur in the file is refused, and the reason quotes the name.
   - A quotation found with runs of whitespace counted as one space is kept. One that isn't found is counted as left out.

   Later tests cover the report data (kept, left out, grouped by file), the commit message, the prompt, and `run` with `llm.generate` and `files.write` stood in.

2. **`ops/names/__init__.py`**, with `MODEL = "sonnet"` and the NAMES.md path constant. `MAX_TURNS = 60` would go in `ask.py`, next to the call that uses it. A constant lives in the module that uses it, and one used by two modules has one home.

3. **`ops/names/findings.py`** (`Pure:`), so the first tests go green:
   - `Finding(Shape)` with `file`, `name`, `taken_for`, `better_name` and `quote`.
   - `NamesOutput` with a generated `example()`.
   - `CheckedFinding` with `quote_found`.
   - `reason_refused(output, files, folder)`.
   - `get_findings`.
   - The small helpers `file_text`, `collapse_whitespace` and a "is this path inside the folder" check.

   Metz would take the duplicate here. `ops/names` can't import `ops/audit`, and import-linter forbids it, so she would copy the two or three tiny helpers. That is cheaper than inventing a shared abstraction in `core` for two callers. The brief's third question on a new public name also says no.

4. **`ops/names/instruction.md`**, the text the model receives. It asks for names a cold reader would get wrong, with the five parts of each finding, and it states the folder rule.

5. **`ops/names/ask.py`** (`Effects:`). It builds the prompt from `this.own_files["instruction.md"]`, `llm.describe(NamesOutput, example)` and the folder's Python files. It calls `llm.generate(..., may_read_files=True, max_turns=60, check=...)`, where the check closes over the folder.

6. **`ops/names/report.py`** (`Pure:`) and **`ops/names/report.md.j2`**. The data is a frozen shape built by pure functions: kept and left-out counts, findings grouped by file, and values already formatted. The template only places and loops. `commit_message` says how many were kept and how many left out.

7. **`ops/names/run.py`** (`Effects:`) last, shaped like the audit's: `ask_the_model`, `get_findings`, `render_report`, `update_names_file`, then `execution.Succeeded(message=...)`. `ask_the_model` raises `execution.Fault` on `llm.Failed`.

8. **Wiring, after green:** `pyproject.toml` (the coverage `include` list, the `source_modules` of the import-linter contracts, and the vulture whitelist for template-read fields) and the pylint line in `.github/workflows/tools.yml`. `ARCHITECTURE.md` also needs the new operation added to its tables.

## Things to settle before step 1

- **The folder comes from `this.request`.** Strip the whitespace, and decide what an empty or nonexistent folder does. A fault is probably wrong, since no retry fixes it. It is more likely an ordinary result with no findings, or a bug.
- **Does "Python files of one folder" include subfolders?** I'd read it as recursive, because `core` has none but `ops/audit` has files only at the top. A test should state the choice either way.
- **The commit type.** The audit uses `Commit(type="audit", ...)`. I didn't check whether the commit-message rules need a `names` type or a `names`-scoped one, or whether `trail=` is required. That needs checking in `core/_commit.py` before the commit message is written.
- **The unchanged-behaviour half of the brief.** Nothing existing may change, so only new files and the wiring lines above are touched.
