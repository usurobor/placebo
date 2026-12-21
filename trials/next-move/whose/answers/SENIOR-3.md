---
arm: SENIOR
n: 3
turns: 21
cost_usd: 0.255816
status: success
---
I've read the brief, both architecture documents, the whole audit operation (`ops/audit/*`), its tests, `pyproject.toml`, the loader and the commit rules. I haven't changed anything. Here is my answer.

## What a senior maintainer does first

They don't start with `ops/names/run.py`. They write the failing tests first, and the pure parts of the operation before the effectful ones. CONVENTIONS requires "a failing test comes first for new behaviour". The audit is the template to copy, and it shows where `names` differs from it.

I would first settle two small decisions that the task leaves open, because a wrong answer to either would cost a rewrite later.

1. **Commit type.** `CommitType` in `core/_commit.py:25` has no type for this operation. The audit uses `audit`, which is defined as "a workflow commits an audit's report".
   - Adding a type would touch `core/_commit.py`, the kernel's commit rules and ARCHITECTURE. It would also raise the three-question "new name" process.
   - The smaller choice is `Commit(type="chore", scope="names", ...)`. I would check `kernel/commit` to see whether the scope `names` has to be registered. I have not read that file, so this is the one thing I'd verify before relying on it.
   - Default: no change to `core`.
2. **Where duplication with the audit is allowed.** `ops.audit` and `ops.names` may not import each other (the import-linter contracts). The quotation check (`file_text`, `collapse_whitespace`, `quotation_is_in_file`) and the `Reply` protocol would therefore be copied.
   - I would copy them, because moving them into `core` is a public-API decision that needs its own change.
   - I'd note the duplicate in the report rather than quietly grow `core`.

## Files, in the order I would create them

**1. `tests/ops/test_names.py`, written first and failing.** It follows the structure of `tests/ops/test_audit.py` and uses `execution.Execution` with `files` and `own_files`. It pins the behaviour from ACCOUNT.md:
- A reply naming a file outside the requested folder is refused. The folder is `this.request`, e.g. `core`, so `core2/x.py` must not count as inside `core`. Include the `..` and absolute-path cases.
- A name that does not occur in the file it gives is refused.
- A quotation is found with whitespace runs collapsed. Found findings are kept and the others are counted as left out.
- NAMES.md is grouped by file.
- The commit message says "N kept, M left out".
- A refused reply becomes `execution.Fault`, and nothing is written.
- `generate` is called with `model="sonnet"`, `may_read_files=True` and `max_turns=60`.
- The instruction file is not empty, like the audit's guard test.

I would also add `tests/integration/test_names_in_sandbox.py`, copied from the audit's sandbox test. It runs the real `core` with only the `claude` command scripted, which is the real-effect evidence principle 9 asks for.

**2. `ops/names/__init__.py`.** Two constants, as in `ops/audit/__init__.py`: `MODEL = "sonnet"` and `MAX_TURNS = 60`. Each constant has one home and is imported where used, per CONVENTIONS. It carries the docstring word `Pure:`.

**3. `ops/names/findings.py` (`Pure:`).**
- `Finding` has `file`, `name`, `taken_for`, `better`, `quote`. These are frozen `Shape`/`Text` fields.
- `NamesOutput` has `findings` and an `example()` for the prompt.
- `reason_refused(out, files, folder)` rejects a file outside the folder or a name that is not in that file's text. It returns a string or `None`, the same way the audit does.
- `CheckedFinding` has `quote_found`, and `get_findings` sets it.

**4. `ops/names/report.py` (`Pure:`).**
- `REPORT = "NAMES.md"` and `TEMPLATE = "report.md.j2"`.
- `ReportData`, with every value already decided.
- `commit_message(findings) -> Commit`, with a subject like `N kept, M left out, in <folder>`. It must stay within the 72-character limit and have no trailing full stop.

**5. `ops/names/report.md.j2`.** The template, with no computation. It lists findings by file, giving the name, what a reader might take it for, the better name and the quotation. It has an empty-result sentence. Pure view.

**6. `ops/names/instruction.md`.** The prompt text. It states the question about names a cold reader would get wrong, the form of the reply, and the rule to use paths from the repository root inside the folder named in the request. It must say that the request's text is the folder.
- This file is where the operation's quality lives, and the tests can only guard it from being empty.
- The ARCHITECTURE principle about "a fresh model reads the calls" applies to this work.

**7. `ops/names/ask.py` (`Effects:`).** `ask_for_findings(this)` calls `llm.generate(..., output=NamesOutput, model=MODEL, may_read_files=True, max_turns=MAX_TURNS, check=...)`. The check binds `this.request.strip()` and `this.files`.

**8. `ops/names/run.py` (`Effects:`).** Only the composed `run`, whose lines are one call each:
```python
reply = ask_the_model(this)
findings = get_findings(reply.value, this.files)
report = render_report(findings, reply, this)
update_names_file(report)
return execution.Succeeded(message=commit_message(findings))
```
`test_the_run_of_every_operation_on_core_is_only_its_steps` enforces this shape.

## Changes to existing files, deliberately minimal

- **`pyproject.toml`.**
  - Add `ops/names/*` to the coverage `include` (line 50) and `ops/names` to `vulture` paths (line 235).
  - Add `ops.names` contracts: no other operation, and no `yaml` or `jinja2`. Add `ops.names` to `ops.audit`, `ops.eng` and `ops.trial` forbidden lists.
  - Add the template-read fields to vulture's `ignore_names`.
  - Without this, the new operation is neither gated nor linted like the audit.
- **`.github/workflows/tools.yml:37`.** Add `ops/names` to the duplicate-code check. It will report the duplication in item 3, so I'd decide whether to accept it or share it.
- **ARCHITECTURE.md.** Say that there are four operations, and update the table, "Where things are" and "Where a model is used". It is a statement of what exists, so it changes in the same commit.
- **`core`.** No change planned. The count stays at 25 public names.

## What I would not do

- I would not add a request file under `ops/names/requests/`. The brief says to add one "only when the task says so", and a request starts a real, billed run.
- I would not touch any `runs/` folder.
- I would not change `core` to share the audit's quotation check.

## Before committing, and the second reading

Run `python3 -m pytest tests -q`, `python3 tools/test_tools.py` and `python3 -m mypy`, each to its end and separately from the commit. Then write the seven-question second reading for each file. Question 2 is the one to take seriously, because the operation is about naming. The riskiest names are `reason_refused` and `Finding.name`: a reader might take `name` for the operation's name.

Question 7 asks whether the request was right. This operation is the audit with a different instruction, a different shape and a different check. I'd report the duplication honestly and propose a shared quotation check in `core` as a separate change, answering the three questions there.

Push with `python3 tools/push.py` and wait for GitHub's `check`, where coverage is measured.
