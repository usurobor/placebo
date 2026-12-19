# One loop, version 2: one structure

Written 18 Dec 2026, 7:10 PM ET, before anything is changed. Follows [version 1](REPORT.md) and [envelope](../envelope/REPORT.md).

## Why

Version 1 proved the pattern by adding a clean piece beside the old one. The repository now shows both: `ops/` and the shared loop on one side, the old trial runner and six hand-written trial scripts on the other. A reader cannot tell which is the design. The envelope trial found no clear change in the solver's answers from asking for JSON, so the solver can use the loop.

## The target

```
ops/<name>/     instruction.md  schema.cue  verify.py  render.py
                REQUEST.md      where the operation is started directly (audit, change)
                fixtures/       its replay inputs
                runs/           its records
tools/step.py   the one loop, and the only place a model is called
tools/trial.py  maps the loop over a trial's tasks, arms and repeats
tools/          report.py  score.py  trail.py  test_tools.py
trials/<name>/  PLAN.md  PREDICTIONS.md  trial.yaml  runs/  REPORT.md
.github/workflows/  one workflow for operations started by a request, one for trials, check, token-check
```

## What changes

1. **One place calls a model.** Five files call `claude` today. After this, only `tools/step.py` does.
2. **One trial runner.** `tools/trial.py` replaces `tools/run.py`. It runs a `trial.yaml` by mapping the loop with `ops/solve` over tasks, arms and repeats, and hands the records to `report.py`.
3. **Trials with stages of their own keep their script** (`own-tasks`, `own-tasks-reask`, `own-tasks-free`, `key-errors`, `fresh-reader`, `one-loop`, `envelope`). Each script makes its calls through `tools/step.py`. Nothing else in them changes.
4. **Fixtures and the request file move under their operation.** An audit is started by changing `ops/audit/REQUEST.md`, as a change is by `ops/change/REQUEST.md`.
5. **One workflow runs any operation started by a request.** It reads which request file changed.
6. **Records are never touched.** No file under any `runs/` folder changes, and no `PREDICTIONS.md`.

## Proof that it still works

- The tests pass, and the committed `prime` report still regenerates identically.
- One real audit through the new workflow.
- One real change with a target: add the `one-loop` trial to the table in `trials/README.md`. This is the first run of the apply path through a model.
- One real trial through `tools/trial.py`: `prime`, arms `none` and `prime-judgment`, task `wrong`, 10 copies each.

## What this leaves

The trials that carry the three patterns were run with the old runner. Their records stand. Running them again through the loop is a repeat of each finding, and belongs in the backlog as that.
