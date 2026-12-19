# One loop, version 2: predictions

Committed 18 Dec 2026, 7:10 PM ET, before anything is changed. By Claude (Fable).

| # | Measure | Prediction |
|---|---|---|
| 1 | Python files outside `runs/` that call `claude` (5 before) | 1: `tools/step.py` |
| 2 | Workflow files (5 before) | 4 |
| 3 | Lines in `tools/*.py` plus `ops/**` outside `runs/` (1,098 before) | Between 1,000 and 1,150: about the same, with `run.py` gone and `trial.py` in |
| 4 | Files under any `runs/` folder changed or deleted | 0 |
| 5 | The committed `prime` report regenerated | Identical |
| 6 | The real audit through the new workflow | Runs to the end; between 0 and 6 findings |
| 7 | The real change: add `one-loop` to the trial table | Applied by the script, tests pass, one commit, the row's numbers match the report |
| 8 | `prime` through `tools/trial.py`, 10 copies per arm: mean with `none` minus mean with `prime-judgment` | Above 0; I expect between 0.5 and 3.5 |
| 9 | Trial scripts that needed more than their model calls rerouted | At most 2 of 7 |

## What each outcome would lead to

| If | Then |
|---|---|
| Prediction 4 fails | Stop and restore the files. Records are evidence |
| Prediction 7 fails in applying or testing | The change operation is not ready. It stays out of use until fixed |
| Prediction 9 fails for most scripts | The scripts stay on a small shared call function, and the record says the loop does not fit staged trials |
| Everything holds | None: the next step is the same either way, predictions recorded as data ([BACKLOG](../../BACKLOG.md)) |
