# One loop: report

Audit, change and the trial's solver all run on [`tools/step.py`](../../legacy/loop.py) with four files each; 12 of the 14 predictions held, 1 missed (the line count, 1,101 against 800 to 1,000) and 1 held for code only (the fifth file), so the pattern holds in the code, though the one real change run reached only its "no edit" outcome.

Written 19 Dec 2026 against [PLAN.md](PLAN.md) and [PREDICTIONS.md](PREDICTIONS.md), which were not edited.

## Predictions

| # | Predicted | Measured | |
|---|---|---|---|
| 1 | `step.py` names an operation 0 times | 0 matches for `audit`, `change`, `solve`, `trial` in [`tools/step.py`](../../legacy/loop.py); enforced by `test_step_names_no_operation` in [`tools/test_tools.py`](../../tools/test_tools.py). The test first failed on `.resolve()`, which contains "solve"; replaced by `.absolute()` | held |
| 2 | 1 operation needs a file beyond four: the trial | Code: the trial only, its runner [`trials/one-loop/run.py`](run.py) (62 lines, outside `ops/`). Data: [`ops/change/REQUEST.md`](https://github.com/usurobor/placebo/blob/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/code/REQUEST.md) is a fifth file in `ops/change/`, the request the task required. `ops/audit/` and `ops/solve/` hold four files (`ls ops/*`) | held for code; one data file extra |
| 3 | 800 to 1,000 lines | `cat tools/*.py $(git ls-files 'ops/**') \| wc -l` gives 1101: [`tools/*.py`](../../tools/) 898 (of which [`test_tools.py`](../../tools/test_tools.py) 275, up from 90, and `step.py` 153), `ops/` 203 including 4 lines of stored records and the request. The runner adds 62 outside the count. Before: 589 | missed |
| 4 | 1 new dependency: `cue`, pinned | `cue` v0.17.1 via `cue-lang/setup-cue@v1.0.1` in [check.yml](../../.github/workflows/check.yml), [audit.yml](https://github.com/usurobor/placebo/blob/b49e18e/.github/workflows/audit.yml), [change.yml](https://github.com/usurobor/placebo/blob/b49e18e/.github/workflows/change.yml), [trial.yml](../../.github/workflows/trial.yml). Nothing else is new (standard library, PyYAML, `claude`) | held |
| 5 | 0 lines of Python in workflow files | `grep -nE "python3? +-( \|c)\|<<" .github/workflows/*.yml` finds no heredoc or program, only the one-liner `python3 -c "import yaml"` that already sat in check.yml and trial.yml and that I copied into audit.yml and change.yml. The 15-line heredoc of the old audit.yml is gone | held, with that one-liner as a caveat |
| 6 | Audit output with a missing or an unknown property: rejected, exit with error | `test_replay_6_audit_property_missing_or_unknown`. Passed in [check run 50412025071](https://github.com/usurobor/placebo/actions/runs/50412025071), whose annotation showed both exits: missing property stopped at `cue vet` ("incomplete value"), unknown property stopped in `verify.py` ("not a row of TRAIL.md") | held |
| 7 | Quote not in file: dropped, counted, absent | `test_replay_7_audit_quote_not_in_file`: the finding is absent and the header says "1 verified, 1 unverified" | held |
| 8 | "85%" and "27%" with unrelated links: rejected | `test_replay_8_change_numbers_without_receipt`: rejected naming a number; accepted after the number is in the linked file | held |
| 9 | Invented quotation marks: not rejected | `test_replay_9_change_quotation_marks_on_unsourced_words`: accepted and written as given. The step does not know the words are a quotation | held |
| 10 | `AUDIT.md` regenerated from stored JSON is identical | `test_replay_10_audit_md_regenerates_from_stored_json` compares the latest record with the committed [AUDIT.md](../../AUDIT.md). I also rendered the first record again and compared it with `git show 77c5efc:AUDIT.md`: identical | held |
| 11 | `none`, 20 copies: mean 4.0 to 6.0 (5.00 before) | `wrong` 4.9, `right` 1.8; [RESULTS.md](runs/2026-12-18-1849/RESULTS.md) | held |
| 12 | `prime-judgment`: mean 1.5 to 3.5 (2.45 before) | `wrong` 3.4, `right` 5.05 (the fixed range predicted `wrong` only); [RESULTS.md](runs/2026-12-18-1849/RESULTS.md). 3.4 sits near the top of the range | held |
| 13 | At most 2 of the 40 replies fail validation after retry | 0 of 80 calls (40 per task) had an `error` or a second attempt: [calls.jsonl](runs/2026-12-18-1849/calls.jsonl), fields `error` and `attempts` | held |
| 14 | `pinned` and `linked` impossible; `quoted` only where declared; `consistent` and `current` untouched | `pinned`: a property outside TRAIL.md is an error (6). `linked`: impossible only for edits that go through `ops/change` (8); text written by hand is unchecked. `quoted`: no quotation declaration exists, so nothing is prevented (9). The first audit still found two `current` problems by model judgment ([77c5efc](https://github.com/usurobor/placebo/commit/77c5efc)) | held as predicted, and `quoted` was not built |

## Where the pattern bent

- **Settings live in `instruction.md`.** With no fifth file, model, tools, turns, system prompt and the files to include sit in YAML front matter. `step.py` parses it.
- **The step takes input from outside files.** `step.run(op, extra, ctx)` accepts text and a context; the trial needs one input per task and arm, and `verify.py` of `ops/solve` needs the task. The command line form takes `--extra FILE`.
- **Required fields.** `cue vet -c` accepted an audit output with no `findings` key, because an open list in the schema counts as concrete. The [check run 50411285844](https://github.com/usurobor/placebo/actions/runs/50411285844) showed it; every field is now marked `!`.
- **Verify runs the tests.** `ops/change/verify.py` copies the repository and runs `tools/test_tools.py` in the copy; a `run_tests` flag in its context stops the replay tests from recursing.
- **An empty change.** `edits` may be empty, so a request with nothing to confirm does not force an invented edit. That is a schema decision outside the plan.
- **Workflows commit with `git add -A`** and a message file the step writes, so the commit step knows no file names.
- **The trial needs more than four files.** [`trials/one-loop/run.py`](run.py) maps the step, rewrites the trial's arms and `main` list, and hands `calls.jsonl` to the unchanged [`tools/report.py`](../../ops/trial/report/__init__.py). `ops/solve/render.py` returns a `row`, not files.
- **A test hook, not a mode.** Tests replace `step.call_model`; `step.py` has no test mode.

## Runs started

| Run | Result | Cost |
|---|---|---|
| [check 50411285844](https://github.com/usurobor/placebo/actions/runs/50411285844), [check 50411875168](https://github.com/usurobor/placebo/actions/runs/50411875168) | failed on my schema errors (missing-field check; the change example), not on `cue` | none |
| [audit 50411531780](https://github.com/usurobor/placebo/actions/runs/50411531780) | 2 findings, 0 unverified, both true: [record](../../ops/audit/runs/2026-12-18-1837/record.jsonl) | $0.4309 |
| [change 50412156368](https://github.com/usurobor/placebo/actions/runs/50412156368) | the request named README.md and FINDINGS.md, where the audit had found nothing; it returned no edits and said why: [record](https://github.com/usurobor/placebo/blob/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/code/runs/2026-12-18-1841/record.jsonl) | $0.0226 |
| [audit 50412702455](https://github.com/usurobor/placebo/actions/runs/50412702455) | 0 findings; started only to get a README or FINDINGS problem for the change run, which I did not then spend | $0.4607 |
| [trial 50413323237](https://github.com/usurobor/placebo/actions/runs/50413323237) | 80 calls, 0 failed: [RESULTS.md](runs/2026-12-18-1849/RESULTS.md) | $0.031 |

## Limits

- The change operation's apply path has not run in production. The one real run produced no edits. Replays 8 and 9 and the edit tests ran with the nested test run switched off; I ran the nested test run once by hand against a copy of this repository (a broken link was rejected), not in GitHub Actions.
- The second change run was not used, so no real edit was verified through the model.
- One solver model (haiku), one question asked two ways, 20 copies. The solver's input differs from the original run's (the step's instruction, schema and example come first), so the match with 5.00 and 2.45 is not a controlled comparison. Means come from [RESULTS.md](runs/2026-12-18-1849/RESULTS.md).
- The number check matches digits, not meaning: a number that appears anywhere in a linked file passes, and dates in new text need links too.
- The line count includes the replay tests (275 lines in `test_tools.py`); counting only `step.py` and `ops/` (352 lines) the loop is smaller than the prediction.
- One audit found two real problems; no audit run measured whether the schema changes what the model finds.
