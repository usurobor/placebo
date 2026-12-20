# One loop, version 2: report

Only `tools/step.py` calls a model now, one runner (`tools/trial.py`) and one request-started workflow (`.github/workflows/operation.yml`) replace the old ones, and the three real runs worked: 8 of the 9 predictions held and 1 missed on its literal count (lines, 1,154 against 1,000 to 1,150, though 1,081 like for like).

Written 19 Dec 2026 against [PLAN-v2.md](PLAN-v2.md) and [PREDICTIONS-v2.md](PREDICTIONS-v2.md), which were not edited. Starting commit: `b49e18e`.

## The layout now

Outside `runs/` and outside `trials/` (`git ls-files | grep -v '/runs/' | grep -v '^trials/'`, notes in brackets):

```
.github/workflows/  check.yml  operation.yml  token-check.yml  trial.yml
ops/audit/          REQUEST.md  instruction.md  schema.cue  verify.py  render.py  fixtures/ (3 json)  runs/
ops/change/         REQUEST.md  instruction.md  schema.cue  verify.py  render.py  fixtures/ (2 json)  runs/
ops/solve/          instruction.md  schema.cue  verify.py  render.py
tools/              step.py  trial.py  report.py  score.py  trail.py  test_tools.py
AGENTS.md AUDIT.md BACKLOG.md CRITERIA.md FINDINGS.md GLOSSARY.md INBOX.md README.md RESEARCH.md TRAIL.md
```

One trial folder, `git ls-files trials/prime`: `PLAN.md`, `PREDICTIONS.md`, `REPORT.md`, `trial.yaml`, and `runs/<time>/` holding `calls.jsonl`, `trial.yaml`, `RESULTS.md`, one chart per question and, for runs through the loop, `steps.jsonl`.

## Predictions

| # | Predicted | Measured | |
|---|---|---|---|
| 1 | 1 Python file outside `runs/` calls `claude`: `tools/step.py` | `grep -rl '"claude"' --include=*.py . \| grep -v /runs/` lists `tools/step.py` and `tools/test_tools.py`; the second only holds the string inside the test that enforces this (`test_only_step_calls_a_model` in [test_tools.py](../../tools/test_tools.py)), which excludes itself | held |
| 2 | 4 workflow files | `ls .github/workflows` gives `check.yml operation.yml token-check.yml trial.yml`: 4 (5 at `b49e18e`) | held |
| 3 | 1,000 to 1,150 lines in `tools/*.py` plus `ops/**` outside `runs/` (1,098 before) | Same file filter at `b49e18e`: 1098. Now: 1154. The 73 lines of fixtures that moved from `tools/fixtures/` into `ops/*/fixtures/` are inside the count now and were outside it before; without them 1081 (`git ls-files 'tools/*.py' 'ops/**'` minus `runs/`, then `wc -l`) | missed as counted, held like for like |
| 4 | 0 files under a `runs/` folder changed or deleted | `git diff --stat b49e18e..HEAD -- '*/runs/*'`: 7 files changed, 171 insertions, all additions (the audit record, the change record, the new prime run). `git log --diff-filter=MD --name-only b49e18e..HEAD -- '*/runs/*'` prints nothing. No `PREDICTIONS` file was modified; the only one in the range, `trials/quota/PREDICTIONS.md`, is an addition by the maintainer | held |
| 5 | Committed `prime` report regenerates identically | `python3 tools/report.py` on a copy of [2026-12-17-1718](../prime/runs/2026-12-17-1718/RESULTS.md): identical apart from the footer line, which `test_report` already skips | held |
| 6 | Real audit through the new workflow: runs to the end, 0 to 6 findings | [Workflow run 50416106201](https://github.com/usurobor/placebo/actions/runs/50416106201) succeeded; commit `fc4f95a`, 0 findings, 85 numbers checked, 71 turns, $0.8385, 2 attempts (the first reply was not JSON; the retry passed). Record: [record.jsonl](../../ops/audit/runs/2026-12-18-1914/record.jsonl) | held |
| 7 | Real change applied by the script, tests pass, one commit, numbers match the report | [Workflow run 50416579061](https://github.com/usurobor/placebo/actions/runs/50416579061), commit `96965c9`: one edit, one row added after `key-errors` in [trials/README.md](../README.md), 3 turns, $0.055, 1 attempt ([record](https://github.com/usurobor/placebo/blob/da54c4a16d2737fc5565ebf3badd9b52e06019d1/ops/code/runs/2026-12-18-1915/record.jsonl)). The row's numbers (12 of 14, 1 missed, 1,101, 800 to 1,000, 1) are all in [REPORT.md](REPORT.md) and the step's number check accepted them | held |
| 8 | `none` minus `prime-judgment`, 10 copies, above 0, expected 0.5 to 3.5 | [RESULTS.md](https://github.com/usurobor/placebo/blob/6cae372e104df1f92a41b92b9934a8057cf8a59f/trials/prime/runs/2026-12-18-1916/RESULTS.md): 5.3 and 3.4, difference 1.9 (95% interval 0.8 to 2.9). 20 calls, 0 failed, cost $0.0075 in [calls.jsonl](https://github.com/usurobor/placebo/blob/6cae372e104df1f92a41b92b9934a8057cf8a59f/trials/prime/runs/2026-12-18-1916/calls.jsonl). [Workflow run 50416709555](https://github.com/usurobor/placebo/actions/runs/50416709555) | held |
| 9 | At most 2 of 7 scripts need more than their model calls rerouted | `git diff --stat b49e18e..HEAD -- 'trials/*/run.py'`: `own-tasks`, `own-tasks-free`, `key-errors` changed one import line; `own-tasks-reask` and `fresh-reader` changed the call itself; `one-loop` not at all; `envelope` also swapped its import of the old runner's `read_number` for `tools/trial.py`'s. 1 of 7 beyond calls | held |

Which outcome this is: the last row of "What each outcome would lead to" in the predictions, everything holds, so the next step is the same either way.

## What I did where the plan was silent

- `step.claude()` takes `cwd`, `resume`, `persist` and `timeout` so that the four different call shapes of the old scripts stay the same: an empty folder unless a caller names one, 600 s by default (1,800 s for operations, 1,500 s for fresh-reader), sessions kept only for the two scripts that resume them. Error texts for a timeout changed to `timed out after N s` everywhere.
- `tools/trial.py` carries only `read_number`; the answer, integer and judge scoring of the old runner is deleted with it (it is in git history at `b49e18e`).
- The filters reach `trial.yml` through the RUN line (`prime 10 haiku --arms none,prime-judgment --tasks wrong`) and a new `extra` input; no extra trial folder was needed.
- `ops/audit/REQUEST.md` is only a trigger; the audit instruction does not read it.

## Where the structure still bends

*19 Dec 2026, note added later; the text below is as first written.* The first, second and third bullets are fixed. `tools/trial.py` runs every `trial.yaml` in the repository: `ops/solve` takes a `value` (a labelled number, any range) or an `answer` (`answer`, `integer`, `judge` tasks), `ops/judge` is a second step for judged tasks, and a solver with `Bash` works in an empty folder as it did. A filtered trial keeps every `main` comparison whose task and arms remain and lists the others in its report. `--dry-run` writes to a temporary folder. The refusal test is replaced by a dry run of every `trial.yaml`.

- **`tools/trial.py` runs one kind of trial.** It refuses, with a message naming the reason, every trial whose tasks it cannot express: `forecast-sweep` (`integer` tasks), `run-it` (`answer` tasks and a solver with `Bash`), and `forecast-articulate`, `forecast-cells`, `forecast-record` (`CHANCE` from 0 to 100, not `COUNT` from 0 to 10); `test_trial_dry_run_and_refusals` checks three of these. A judge-scored task has no home yet. Only `prime` runs through it.
- **Filtered trials lose their `main` comparison.** The prime run reports "No main comparison was named before the run" because the comparisons name `prime` and `placebo`, which the filter removed. The difference is in the table, not in the answer line.
- **The `ops/solve` schema is fixed at a count from 0 to 10.** A new task shape means a new operation or a wider schema.
- **Seven scripts keep their own runners** (as planned), and the maintainer's new `trials/quota/run.py` also calls `step.claude()`.
- **The workflow loops over every request file a push changed, one commit each.** A push that changes two request files was not tested.
- **Workflow files still hold one-liners** (`python3 -c "import yaml"` guards in `check.yml`, `operation.yml`, `trial.yml`), kept because a bare `pip install` is refused on the runner's system Python.
- **I committed once with a failing test** (`6832126`, broken links to the removed workflows from [REPORT.md](REPORT.md)) and fixed it in `4a4bfcd` with `Trail: passing`. The check run of `6832126` failed, as it should.

## Limits

- One real run of each operation, and the audit found nothing, so this shows that the pipeline runs, not that audits find more or less than before.
- The workflow's `cue` steps ran only in Actions; locally the `cue` tests skipped.
- Cost and turns are as recorded in the step records, one run each.
