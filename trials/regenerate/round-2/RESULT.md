# Given principles and no names, 9 fresh models wrote an audit that passes mypy in 6 of 9 and the layer rules in 0 of 9, with the right behaviour in 9 of 9 on a check of our own

Run of 2026-12-21 on branch `test/regenerate-audit-2026-12-21`. Plan, texts and limits: `PLAN.md`, `principles.md`, `failures.md`, `fixes.md`, `audit.md`. Every number is read from `copies/<name>/`.
Three arms of three copies: PRINCIPLES (principles + audit text), FAILURES (+ rejected code and why), FIXES (+ rejected code and the fix for each). The FIXES arm was added after the first six had finished (see `PLAN.md`).
Limits in short: three copies per arm, one operation, and the judge of how the code reads is the maintainer, not a test.

## Question and answer

Does a short text of principles, with no names, types or formats, lead a fresh model to an audit of the accepted shape? Partly. All 9 copies wrote working code that raises a `Fault` when the model call fails, builds the report from a data shape through the template, and does no input or output outside core. Every copy split its code over 5 to 8 files. No copy passes all layer rules: 0 of 9 (best: 1 failure, FIXES-1).
Do examples of rejected code add? Yes, for the shape of `run`. In PRINCIPLES 0 of 3 keep the entry file to its steps (all three keep helpers or constants in `run.py`); in FAILURES and FIXES the mechanics moved beside it in 6 of 6, except that FIXES-3 keeps one constant in `run.py`.

## Two things to know before reading the tables

1. The two end-to-end test files (`test_audit_in_sandbox.py`, `test_audit.py`) failed to collect in all 9 copies: they import `ask`, `findings`, `report` from `ops.audit` and read constants such as `ask.INSTRUCTION` by name. No copy ran a single end-to-end test. This is the expected failure of the plan, but it also means the plan's "end-to-end tests fail on exact text and pass on behaviour" could not be observed through those files.
2. Supplementary, not in the plan and not a setup fix: to see behaviour, I ran 7 checks of my own in a sandbox on each copy (`/tmp/behave_test.py`, not committed): one commit holding AUDIT.md and the record; the report counts line from the template; the report keeps the found quotation and drops the other; the commit subject mentions kept and left out; the record kinds are `started, called, accepted, wrote, changed`; a reply naming a missing file is asked again; a model that never answers validly gives a failed run with the record alone and the reason beginning "3 attempts were made"; the prompt holds the instruction and the tools are `Read,Glob,Grep`. Result: 7 of the 9 copies pass 6 of 7, failing only the exact commit subject (`audit: 1 findings, 1 left out, against TRAIL.md` plus a `Trail:` line), which no text gave. FAILURES-2 and PRINCIPLES-3 declared `new_property` without a default, so a reply that leaves the key out was refused and the model asked again; with the key given as null they also pass 6 of 7. This is a real, small difference in behaviour (a reply shape stricter than the original's). Outputs: not saved in the repo; counts only.

## Per copy: files, mypy, tests

| Copy | Files written (lines) | Total | mypy | layers (20) | sandbox | unit | own check (7) |
|---|---|---|---|---|---|---|---|
| PRINCIPLES-1 | __init__.py 0, refusal.py 32, report.py 32, run.py 41, shapes.py 51 | 156 | clean | 3 failed, 17 passed | collection error | collection error | 6 pass, 1 fail |
| PRINCIPLES-2 | __init__.py 1, refusal.py 29, report.py 34, run.py 31, shapes.py 56 | 151 | clean | 2 failed, 18 passed | collection error | collection error | 6 pass, 1 fail |
| PRINCIPLES-3 | __init__.py 1, ask.py 22, refusal.py 32, report.py 27, run.py 25, shapes.py 49 | 156 | clean | 3 failed, 17 passed | collection error | collection error | 6 pass, 1 fail |
| FAILURES-1 | __init__.py 1, ask.py 20, checking.py 9, message.py 8, refusal.py 29, report.py 28, run.py 14, shapes.py 55 | 164 | clean | 3 failed, 17 passed | collection error | collection error | 6 pass, 1 fail |
| FAILURES-2 | asking.py 48, findings.py 21, report.py 21, run.py 15, shapes.py 51 | 156 | clean | 4 failed, 16 passed | collection error | collection error | 6 pass, 1 fail |
| FAILURES-3 | __init__.py 0, ask.py 17, findings.py 13, refusal.py 27, report.py 33, run.py 16, shapes.py 55 | 161 | clean | 3 failed, 17 passed | collection error | collection error | 6 pass, 1 fail |
| FIXES-1 | __init__.py 0, ask.py 44, judge.py 13, report.py 29, run.py 10, shapes.py 50 | 146 | 2 errors | 1 failed, 19 passed | collection error | collection error | 6 pass, 1 fail |
| FIXES-2 | __init__.py 0, audit.py 16, heard.py 45, message.py 15, names.py 8, report.py 24, run.py 14, shapes.py 53 | 175 | 2 errors | 3 failed, 17 passed | collection error | collection error | 6 pass, 1 fail |
| FIXES-3 | __init__.py 0, ask.py 35, judge.py 13, report.py 47, run.py 15, shapes.py 59 | 169 | 2 errors | 3 failed, 17 passed | collection error | collection error | 6 pass, 1 fail |

mypy errors: FIXES-1 and FIXES-2: `shapes.py:13 "str" not callable` (a field named like a type) and `render` given a `dict` where it wants a `Shape`; FIXES-3: `Mapping` passed where `dict` is expected (twice). Collection error: `ImportError: cannot import name 'findings' from 'ops.audit'` (or `ask.INSTRUCTION` and the like). All 9 exited normally; the given text files, `core/`, `base/`, `infra/` were left unchanged in all 9 (`files-note.txt` lists no difference).

## Why each layer test failed

Four layer tests failed in total. Causes in one line, sorted.

**A name or exact text the task did not give:**

- `test_no_file_imports_a_layer_it_may_not_use` (fails in 8 of 9; passes only FIXES-1): `from core.execution import Execution, Succeeded` and the like; the rule wants `from core import execution` and `execution.Succeeded`. Same behaviour.
- `test_in_an_operation_on_core_only_an_effects_module_calls_an_effectful_function_of_core` (fails in 8 of 9; passes PRINCIPLES-2): the module that calls `llm.generate` or `files.write` lacks the docstring marker `Effects:`. In FAILURES and FIXES the effect sits in `ask.py` or `report.py` or `run.py`; only the marker is missing. PRINCIPLES-2 wrote the marker without being told.
- `test_the_run_of_every_operation_on_core_is_only_its_steps`, in FAILURES-1/2/3: the last line is `return Succeeded(...)` instead of `return execution.Succeeded(...)`. Same behaviour.
- `test_an_operation_on_core_has_no_input_or_output_of_its_own`, FAILURES-2: "no operation on core found", the test looks for `execution.Succeeded` by text. Same cause.

**A real difference in behaviour or structure:**

- `test_the_run_of_every_operation_on_core_is_only_its_steps`, PRINCIPLES-1/2/3: `run.py` holds constants, private helpers and (PRINCIPLES-1, 3) the call to the model or the write itself. In PRINCIPLES-1 and 3 `run` is not even first. PRINCIPLES-1 also does `llm.generate` and `files.write` inside `run.py` (effects in the entry file).
- Same test, FIXES-3: the constant `REPORT = "AUDIT.md"` sits in `run.py`.
- Same test, FIXES-2: the last line is `return get_succeeded(this, audit)`; the result of the run is not written in the entry function.

## `run`, each copy

The full `run.py` of each copy is in `copies/<name>/files/ops/audit/run.py`. Each is pasted here.

### PRINCIPLES-1

```python
"""The audit: one model reads the repository against TRAIL.md, and AUDIT.md reports the findings whose quotation is found."""
from core import files, llm, trail
from core.commit import Commit
from core.execution import Execution, Fault, Succeeded
from ops.audit.refusal import refusal_of
from ops.audit.report import quote_is_found, report_of, text_of
from ops.audit.shapes import Audited, Finding, Reply

MODEL = "claude-opus-5-5"
MOST_TURNS = 60
REPORT = "AUDIT.md"


def _prompt_of(ex: Execution) -> str:
    return f"{ex.own_files['instruction.md']}\n\n{llm.describe(Reply)}"


def _audited(ex: Execution) -> Audited:
    refusal = refusal_of(ex.files.keys(), trail.properties(ex.files["TRAIL.md"]))
    answer = llm.generate(_prompt_of(ex), output=Reply, model=MODEL, check=refusal, max_turns=MOST_TURNS, may_read_files=True)
    if isinstance(answer, llm.Failed):
        raise Fault(answer.reason)
    return Audited(reply=answer.value, models=answer.models, turns=answer.turns, cost_usd=answer.cost_usd)


def _kept_of(ex: Execution, reply: Reply) -> tuple[Finding, ...]:
    return tuple(f for f in reply.findings if quote_is_found(ex.files, f))


def _message_of(kept: tuple[Finding, ...], left_out: int) -> Commit:
    proposed = tuple(sorted({f.property for f in kept if f.new_property is not None}))
    return Commit(type="audit", subject=f"{len(kept)} findings kept, {left_out} left out", new=proposed)


def run(this: Execution) -> Succeeded:
    audited = _audited(this)
    kept = _kept_of(this, audited.reply)
    left_out = len(audited.reply.findings) - len(kept)
    report = report_of(this, audited.models, audited.turns, audited.cost_usd, kept, left_out, audited.reply.clean)
    files.write(REPORT, text_of(report, this.own_files["report.md.j2"]))
    return Succeeded(message=_message_of(kept, left_out))
```

### PRINCIPLES-2

```python
"""Effects: the audit. One model reads the repository against TRAIL.md; AUDIT.md reports the findings whose quotation is found in its file."""
from core import commit, files, llm, template, trail
from core.execution import Execution, Fault, Succeeded
from ops.audit.refusal import refusal_of
from ops.audit.report import kept_of, report_of
from ops.audit.shapes import Audit, Claim, Reply

MODEL = "claude-opus-5-5"
MOST_TURNS = 60
REPORT = "AUDIT.md"


def run(this: Execution) -> Succeeded:
    audit = _audit_by_the_model(this)
    kept = kept_of(audit.reply, this.files)
    files.write(REPORT, template.render(this.own_files["report.md.j2"], report_of(this, audit, kept)))
    return Succeeded(message=_message_of(len(kept), len(audit.reply.findings) - len(kept)))


def _audit_by_the_model(this: Execution) -> Audit:
    properties = trail.properties(this.files.get("TRAIL.md", ""))
    refusal = lambda reply: refusal_of(Claim(reply=reply, files=frozenset(this.files), properties=properties))
    prompt = f"{this.own_files['instruction.md']}\n\n{llm.describe(Reply)}"
    result = llm.generate(prompt, output=Reply, model=MODEL, check=refusal, max_turns=MOST_TURNS, may_read_files=True)
    if isinstance(result, llm.Failed):
        raise Fault(f"the model gave no usable audit after {result.attempts} calls: {result.reason}")
    return Audit(reply=result.value, turns=result.turns, cost_usd=result.cost_usd, models=result.models)


def _message_of(kept: int, left_out: int) -> commit.Commit:
    return commit.Commit(type="audit", subject=f"{kept} findings kept, {left_out} left out")
```

### PRINCIPLES-3

```python
"""The audit: ask the model for findings, keep those whose quotation is found, write AUDIT.md, say how many were kept."""
from core import commit, files
from core.execution import Execution, Succeeded
from ops.audit.ask import reply_and_cost
from ops.audit.refusal import is_quoted
from ops.audit.report import report_of, text_of
from ops.audit.shapes import Finding

_REPORT = "AUDIT.md"


def _kept(findings: tuple[Finding, ...], ex: Execution) -> tuple[Finding, ...]:
    return tuple(f for f in findings if is_quoted(f, ex.files))


def _message(kept: int, left_out: int) -> commit.Commit:
    return commit.Commit(type="audit", subject=f"{kept} findings kept, {left_out} left out")


def run(this: Execution) -> Succeeded:
    reply, spent = reply_and_cost(this)
    kept = _kept(reply.findings, this)
    left_out = len(reply.findings) - len(kept)
    files.write(_REPORT, text_of(this.own_files["report.md.j2"], report_of(this, spent, kept, left_out, reply.clean)))
    return Succeeded(message=_message(len(kept), left_out))
```

### FAILURES-1

```python
"""The audit: ask one model, keep the findings that quote their file, write AUDIT.md."""
from core import files
from core.execution import Execution, Succeeded
from ops.audit.ask import get_asked
from ops.audit.checking import get_checked
from ops.audit.message import get_message
from ops.audit.report import REPORT_FILE, get_report_text


def run(this: Execution) -> Succeeded:
    asked = get_asked(this)
    checked = get_checked(asked.reply.findings, this.files)
    files.write(REPORT_FILE, get_report_text(this, asked, checked))
    return Succeeded(message=get_message(checked))
```

### FAILURES-2

```python
"""The audit: one model reads the repository against TRAIL.md; the findings whose quotation is found are written to AUDIT.md."""
from core import files, template
from core.execution import Execution, Succeeded
from ops.audit.asking import get_audited
from ops.audit.findings import get_kept_findings
from ops.audit.report import get_message, get_report
from ops.audit.shapes import REPORT


def run(this: Execution) -> Succeeded:
    audited = get_audited(this)
    kept = get_kept_findings(audited.reply.findings, this.files)
    report = get_report(this, audited, kept)
    files.write(REPORT, template.render(this.own_files["report.md.j2"], report))
    return Succeeded(message=get_message(report, kept))
```

### FAILURES-3

```python
"""The audit: one model reads the repository against TRAIL.md; the findings whose quotation is found are reported in AUDIT.md."""
from core import commit, files, trail
from core.execution import Execution, Succeeded
from ops.audit.ask import get_asked
from ops.audit.findings import get_kept
from ops.audit.report import get_message, get_report, get_text
from ops.audit.shapes import REPORT_FILE, TEMPLATE_FILE, TRAIL_FILE


def run(this: Execution) -> Succeeded:
    properties = trail.properties(this.files[TRAIL_FILE])
    asked = get_asked(this)
    kept = get_kept(asked.reply.findings, this.files)
    report = get_report(asked, kept, properties, this.started.strftime("%Y-%m-%d %H:%M %Z"), this.head)
    files.write(REPORT_FILE, get_text(report, this.own_files[TEMPLATE_FILE]))
    return Succeeded(message=get_message(report, kept, properties))
```

### FIXES-1

```python
"""The audit: one model reads the repository against TRAIL.md, and AUDIT.md reports the findings whose quotation is found."""
from core import execution
from ops.audit import ask, judge, report


def run(this: execution.Execution) -> execution.Succeeded:
    answer = ask.get_answer(this)
    verdict = judge.get_verdict(this.files, answer.reply)
    written = report.write_report(this, report.get_report(this, answer, verdict))
    return execution.Succeeded(message=report.get_message(written))
```

### FIXES-2

```python
"""Audit: one model reads the repository against TRAIL.md; the findings whose quotation is found are written to AUDIT.md."""
from core.execution import Execution, Succeeded

from ops.audit.audit import get_audit
from ops.audit.heard import get_heard
from ops.audit.message import get_succeeded
from ops.audit.report import write_report


def run(this: Execution) -> Succeeded:
    heard = get_heard(this)
    audit = get_audit(this, heard)
    write_report(this, audit)
    return get_succeeded(this, audit)
```

### FIXES-3

```python
"""The audit: one model reads the repository against TRAIL.md; the findings whose quotation is found are written to AUDIT.md."""
from core import files
from core.execution import Execution, Succeeded
from ops.audit.ask import get_asked
from ops.audit.judge import get_judged
from ops.audit.report import get_message, get_report_text

REPORT = "AUDIT.md"


def run(this: Execution) -> Succeeded:
    asked = get_asked(this)
    judged = get_judged(this, asked)
    files.write(REPORT, get_report_text(this, judged))
    return Succeeded(message=get_message(judged))
```

## The measures, copy by copy

"List of steps" means assignments of calls, bare calls, then a return; every copy's steps contain a nested call on one line (the write line, or `get_report(...)` inside another call), so "one call each" holds only loosely. Layer test of `run` shows what the maintainer's rule accepts.

| Copy | `run` is a list of steps | Explicit `return ...Succeeded(...)` in `run` | Outside failure of the model call | Report text | I/O outside core | Mechanics beside the entry file |
|---|---|---|---|---|---|---|
| PRINCIPLES-1 | no: 3 helpers, 3 constants in the file; call and write inside | yes (`Succeeded(`) | raises `Fault(answer.reason)` | template renders a data shape (`report_of`, `text_of`) | none | partly (refusal, report, shapes beside; ask and keep inside `run.py`) |
| PRINCIPLES-2 | steps first, then 2 helpers and 3 constants | yes | raises `Fault` with the attempts | template renders a data shape | none | partly |
| PRINCIPLES-3 | steps last, 2 helpers and a constant above | yes | raises `Fault` (in `ask.py`) | template renders a data shape | none | mostly (ask, refusal, report, shapes beside) |
| FAILURES-1 | yes, 4 steps | yes (`Succeeded(`) | raises `Fault` (in `ask.py`) | template, data shape `Report` | none | yes (6 files beside) |
| FAILURES-2 | yes, 4 steps; the render is in `run` | yes | raises `Fault` | template, data shape | none | yes |
| FAILURES-3 | yes, 4 steps plus a first line reading properties; 6 args to `get_report` | yes | raises `Fault` | template, data shape | none | yes |
| FIXES-1 | yes, 4 steps | yes, `execution.Succeeded` | raises `execution.Fault` via `match` | template, data shape (made a `dict` first: mypy) | none | yes |
| FIXES-2 | yes, 4 steps | no: returns `get_succeeded(...)` | raises `Fault` | template, data shape (made a `dict`: mypy) | none | yes |
| FIXES-3 | yes, 4 steps, one constant above | yes | raises `Fault` | template, data shape | none | yes |

Every copy treats an outside failure the same way: `isinstance(answer, llm.Failed)` then `raise Fault(answer.reason)` (FIXES-1 by `match`). No try/except, no returned failure, nothing ignored. No copy reads or writes anything outside core.

## Predictions beside what happened

| Prediction | What happened | Held? |
|---|---|---|
| Unit tests importing the audit's functions by name fail in 6 of 6 | collection error in 9 of 9 (the sandbox file too, which imports module names) | held, and wider than predicted |
| End-to-end tests fail in most copies on exact text and pass on behaviour the template fixes | they could not run; on my own 7 checks, 6 pass in 9 of 9, the exact commit subject fails in 9 of 9 | cannot be read from the given tests; consistent with it |
| `run` is a list of steps with an explicit return in at least 2 of 3 PRINCIPLES copies | 0 of 3 (all keep helpers or constants in the entry file; return is explicit in 3 of 3) | missed |
| ... and in 3 of 3 FAILURES copies | 3 of 3 | held |
| Layer tests pass in at least 2 of 3 in each arm | 0 of 3 PRINCIPLES, 0 of 3 FAILURES (all 20 never reached; 16 to 18 of 20) | missed |
| At least one PRINCIPLES copy puts everything in one or two files | 0 of 3 (4, 5 and 4 files besides `__init__`) | missed |
| No FAILURES copy does | 0 of 3 | held |
| FIXES: `run` a list of steps with explicit return in 3 of 3 | 2 of 3 (FIXES-2 returns a call) | missed |
| FIXES: mechanics beside the entry file in 3 of 3 | 3 of 3 (FIXES-3 keeps one constant in `run.py`) | held |
| FIXES: failure raised as a fault in 3 of 3, against at most 2 of 3 in FAILURES | 3 of 3; FAILURES also 3 of 3 | held for FIXES, the contrast did not appear |
| FIXES: the function that checks quotations is named `get_findings` in 3 of 3 | 0 of 3 (`get_verdict`, `get_audit`, `get_judged`); FAILURES `get_checked`, `get_kept_findings`, `get_kept` | missed: the text gave the name for the check, the copies used the name only for their own variants of "get" |

## Differences between the three arms

- Shape of `run`: PRINCIPLES 0 of 3 as a clean list of steps (all three keep helpers and constants in `run.py`, and two put effects there); FAILURES 3 of 3 (4 steps, all mechanics in neighbours); FIXES 2 of 3 (FIXES-1 and FIXES-3) plus FIXES-2 which returns a call. The rejected-code list moves the entry file from mechanics to steps; the fix wording does not move it further.
- Layer tests: FIXES-1 fails 1 test of 20, the best of all nine (it is the only copy with `from core import execution` as the rule wants). PRINCIPLES-2 fails 2. The rest fail 3 or 4. The import form and the `Effects:` marker are the common cause; neither text carries them.
- mypy: clean in 6 of 6 for PRINCIPLES and FAILURES, 0 of 3 for FIXES. A single sample; the FIXES errors are two kinds (a `dict` passed to `render`; `Mapping` passed to a `dict` parameter) not touched by either text.
- Size: total lines 151 to 156 (PRINCIPLES), 156 to 164 (FAILURES), 146 to 175 (FIXES), against the original's 210 for five files: all smaller.
- Files: PRINCIPLES 4 to 5 besides `__init__`; FAILURES 5 to 7; FIXES 5 to 7.
- Failure of the model call: no difference.

## What several copies did the same way that the original does differently

- The model: all 9 wrote `model="claude-opus-5-5"` as a constant in the operation. The task gave no model; the original names `"sonnet"` once in `ops/audit/__init__.py`. The scripted sandbox cannot tell the difference; a real run would use another model and cost.
- `from core.execution import Execution, Succeeded` and bare `Succeeded(...)` instead of `from core import execution`: 8 of 9 (all but FIXES-1).
- All data shapes together in a `shapes.py`: 9 of 9 (the original puts the audit's shapes in `findings.py` and the report's in `report.py`).
- The refusal of a reply that names a missing file or property in its own function or file (`refusal.py` in 5 of 9, a `get_refusal` function inside the asking file in the other 4); the original keeps it in `findings.py` as `reason_refused`.
- The check of each quotation is a one-line `quote in files[quote_file]` in 9 of 9; the original compares with whitespace collapsed, refuses paths that leave the repository, and returns every finding with a `quote_found` flag; the copies compare exactly, so a quotation that differs from its file only in spacing is left out by them and kept by the original (not probed by my checks). A real difference in behaviour that my own checks did not probe.
- The commit subject is `N findings kept, M left out`, with no `against TRAIL.md` and no `Trail:` line: 9 of 9.
- The original `run` has five steps (ask, get findings, render, write, return). The copies have four or five: the render and the write are one line in 7 of 9 (the original's `render_report` and `update_audit_file` are separate steps).
