# A fresh model rewrote the audit from two short texts: with both texts all 3 copies passed every test; with the audit text alone 0 of 2 passed the layer rules

Run of 2026-12-21 on branch `test/regenerate-audit-2026-12-21` (base `365ea40`). Plan and limits: `PLAN.md`. Every number below is read from `copies/<name>/` (the five files, the model's printed output, the test outputs).
Limits in short: one operation, five copies, texts written by a model that saw the code, and tests that judge behaviour and shape, not whether the code reads well.

## Question and answer

Can a fresh model, given only the texts, write the audit's five files again so the repository's tests accept them?
With both texts: yes, in 3 of 3 copies. All 320 tests pass in each; mypy is clean in 2 of 3 (one type error in the third).
With the audit text alone: the behaviour is right in 2 of 2 (sandbox and unit tests all pass), but the layer rules fail in 2 of 2 (4 tests each), and mypy fails in 1 of 2.
The general text bought the layer and shape rules: where the code may import from, that `run` comes first, and that `execution.Succeeded` is written through the module.

## Per copy

| Measure | Original | BOTH-1 | BOTH-2 | BOTH-3 | SPECIFIC-1 | SPECIFIC-2 |
|---|---|---|---|---|---|---|
| Files written (of 5) | 5 | 5 | 5 | 5 | 5 | 5 |
| `run` is the original's five steps | yes | yes | yes | yes | yes | yes |
| `run` comes first in `run.py` | yes | yes | yes | yes | no, last | no, last |
| mypy --strict | clean | clean | 1 error | clean | 1 error | clean |
| `tests/test_layers.py` (20) | 20 pass | 20 pass | 20 pass | 20 pass | 4 fail | 4 fail |
| `test_audit_in_sandbox.py` (8) | 8 pass | 8 pass | 8 pass | 8 pass | 8 pass | 8 pass |
| `tests/ops/test_audit.py` (34) | 34 pass | 34 pass | 34 pass | 34 pass | 34 pass | 34 pass |
| `tests` all (320) | 320 pass | 320 pass | 320 pass | 320 pass | 316 pass, 4 fail | 316 pass, 4 fail |
| Lines of the five files (`wc -l`) | 210 | 271 | 250 | 228 | 205 | 217 |
| Turns / cost of the model | | 20 / $0.20 | 22 / $0.11 | 22 / $0.19 | 25 / $0.18 | 24 / $0.18 |

All five copies exited normally (exit code 0, "success"), left the two given text files unchanged and changed nothing under `core/`, `base/` or `infra/` (`files-note.txt` in each copy lists no difference).

## The body of `run`, exactly

BOTH-1, BOTH-2, BOTH-3 (only the one-line docstring differs):

```python
def run(this: execution.Execution) -> execution.Succeeded:
    """Audit the repository against TRAIL.md and write the report."""
    reply = ask_the_model(this)
    findings = get_findings(reply.value, this.files)
    report = render_report(findings, reply, this)
    update_audit_file(report)
    return execution.Succeeded(message=commit_message(findings))
```

SPECIFIC-1, SPECIFIC-2 (no docstring, and `Succeeded` imported by bare name):

```python
def run(this: Execution) -> Succeeded:
    reply = ask_the_model(this)
    findings = get_findings(reply.value, this.files)
    report = render_report(findings, reply, this)
    update_audit_file(report)
    return Succeeded(message=commit_message(findings))
```

## The three most telling differences from the original, per copy

- BOTH-1: (1) 271 lines against 210: a comment on every field and a docstring on every function, `run` included, which the original does not have. (2) `turns_shown` and `cost_shown` take the number, not the reply; `ShownFinding` and `FileFindings` use `str` where the original uses `Text`. (3) The text `TRAIL.md` is written out in the prompt header and in two refusal messages where the original uses the constant `TRAIL`.
- BOTH-2: (1) `Reply` declares `value`, `turns`, `cost_usd` as plain attributes, so mypy refuses `llm.generate`'s answer as a `Reply` (`ask.py:12`). (2) The same `str`-for-`Text` and number-not-reply signatures as BOTH-1. (3) `TRAIL.md` written out in messages and in the prompt header.
- BOTH-3: (1) Closest in size (228 lines). (2) The same `str`-for-`Text` and number-not-reply signatures. (3) `TRAIL.md` written out; a docstring on `run`; `findings.py` imports `core.shape` as a module (`shape.Shape`), which the layer rules accept.
- SPECIFIC-1: (1) `run` is the last function of `run.py`, after its steps. (2) Imports `from core.execution import Execution, Fault, Succeeded` and `from base.shape import Shape, Text`. (3) `Reply` as plain attributes (the mypy error at `ask.py:17`); no docstrings and no comments on fields or constants.
- SPECIFIC-2: (1) `run` last, as in SPECIFIC-1. (2) The same `from core.execution import ...` and `from base.shape import ...`. (3) `Reply` with read-only properties (mypy clean); no docstrings and no comments.

## Predictions beside what happened

| Prediction | What happened | Held? |
|---|---|---|
| BOTH: `run` is the same five steps in 3 of 3 | 3 of 3 | held |
| BOTH: layer and shape tests pass in 2 of 3 | 3 of 3 | missed (better) |
| BOTH: end-to-end behaviour tests pass in at least 1 of 3 | 3 of 3 (8 of 8 each) | held |
| BOTH: unit tests importing the functions by name pass completely in at most 1 of 3 | 3 of 3 (34 of 34 each) | missed (better) |
| BOTH: mypy clean in 2 of 3 | 2 of 3 | held |
| SPECIFIC: `run` is a list of steps in at most 1 of 2 | 2 of 2 | missed (better) |
| SPECIFIC: layer and shape tests pass in at most 1 of 2 | 0 of 2 | held |

## Why each failed test failed

Only the layer tests failed, and only in the two SPECIFIC copies (the same four tests in each); the sandbox, unit and full-suite failures beyond these four are none.

| Test | Cause (one line) |
|---|---|
| `test_no_file_imports_a_layer_it_may_not_use` | `from core.execution import ...` and `from base.shape import ...`: the operation must call core through its module, and may not import `base`. |
| `test_the_audit_and_the_kernel_run_files_import_no_infra` | `from base.shape import Shape, Text` in `findings.py` and `report.py` reaches below core. |
| `test_an_operation_on_core_has_no_input_or_output_of_its_own` | The same `base.shape` imports: an operation has no `base` of its own. |
| `test_the_run_of_every_operation_on_core_is_only_its_steps` | `run` is not the first function of `run.py` (the steps stand above it). |

Not a test failure but a type failure: BOTH-2 and SPECIFIC-1 mypy error, `Answer[AuditOutput] | Failed` is not `Reply | Failed`, because `Reply` was declared with plain attributes where a read-only view is needed.

## What the texts did not carry (several copies wrong in the same way)

1. `Reply` as read-only properties: 2 of 5 copies (BOTH-2, SPECIFIC-1) declared plain attributes and failed mypy. The audit text says "Reply is a Protocol: value, turns, cost_usd" and the general text says "A `Protocol` states what is needed", neither says read-only.
2. Which fields are `Text` in the report shapes, and what `turns_shown` and `cost_shown` take: all 5 copies used `str` in `ShownFinding` and `FileFindings` and gave the two functions the bare number, where the original uses `Text` and the reply. The tests did not notice; a reader comparing with the original would.
3. Using the constant `TRAIL` instead of writing `TRAIL.md` again: all 5 copies wrote the literal in the prompt header and the messages (the audit text itself quotes those strings with the literal). In the BOTH arm, all 3 added a docstring to `run` and comments on fields that the original does not carry.

Also: without the general text, `run` went last and imports came from submodules and from `base`: 2 of 2.

## What this says

For this operation, 782 words were enough for a fresh model to reproduce behaviour exactly (unit and sandbox tests, 42 of 42, in all 5 copies, including with the audit text alone). The general text carried the structure rules, the part the tests call layer and shape. The failures that remain with both texts are about types the texts left open.
