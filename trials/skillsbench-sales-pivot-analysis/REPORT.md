# SkillsBench `sales-pivot-analysis`: three arms, five runs each

16 December 2026. Task at `c4fd665`. Solver: a Claude Haiku subagent with file and shell tools. Scored by the task's own test file (23 tests that run, 3 skipped); a run passes when none fails. Predictions were committed first, in `24452b6`.

**Skill minus none: +4.0 tests passed per run (22.0 against 18.0), and 1 run passed against 0. Five runs per arm cannot separate these (exact permutation test, p = 0.33).**

| Arm | Runs passed | Tests passed per run | Mean | Runs with real pivot tables | Tokens per run |
|---|---|---|---|---|---|
| none | 0 of 5 | 12, 22, 22, 12, 22 | 18.0 | 3 of 5 | 83,880 |
| placebo | 0 of 5 | 22, 12, 12, 11, 12 | 13.8 | 1 of 5 | 88,968 |
| skill | 1 of 5 | 21, 22, 22, 22, 23 | 22.0 | 5 of 5 | 92,526 |

Other contrasts, same test: skill minus placebo +8.2 (p = 0.04); placebo minus none −4.2 (p = 0.37). Real pivot tables in 5 of 5 skill runs against 4 of 10 runs without the skill (Fisher exact, p = 0.04). Nothing here is corrected for making several comparisons. Rows are in [runs/table.csv](runs/table.csv).

## What it showed

1. **The skill made one thing reliable.** Every skill run built real pivot tables with the library the skill describes. Without it, six of ten runs wrote formula tables and said the library cannot make pivot tables. The other four found their own route through LibreOffice.
2. **One test decides almost every run, and no skill addresses it.** Fourteen of fifteen runs failed `test_state_values_are_valid`: the PDF has four regions under "Other Territories", and the test rejects that value. The task text does not say to drop them. The one passing run dropped them through its join.
3. **So the pass-or-fail outcome sits at the floor for a reason outside the skill.** By runs passed, `trial.sensitive.open` fails for this task. The room a skill can use is in the 11 pivot tests.
4. **The placebo arm scored below `none`.** The gap is within noise at this size. It comes from how many solvers happened to find the LibreOffice route.
5. **The skill arm cost about 10% more tokens per run than `none`.**

## Limits

- **This folder is not the benchmark's environment.** LibreOffice is installed here and absent from the task's image. It gave no-skill solvers a route the benchmark does not offer, which lowers the measured effect.
- **Arms ran one after another**, none, then placebo, then skill, to keep the skill off disk. Any drift over the hour is confounded with the arm.
- **Solvers are not clean.** Several subagents reported seeing a note from this session about the casebook. They did not act on it, but a subagent carries more context than the task.
- **One placebo run was still working when first scored** (17 tests). Its final file scores 22, and the table holds the final score.
- **One task, five runs.** The 26 output files stay out of the repository; the table holds a hash of each.

## Predictions

| # | Prediction | Result |
|---|---|---|
| 1 | The scorer fails an empty folder | held: 26 errors |
| 2 | `none` passes 0 runs of 5 | held |
| 3 | `skill` passes 2 runs of 5, and more tests than `none` in every run | wrong: 1 run passed; skill runs scored 21 to 23 while three `none` runs scored 22 |
| 4 | `placebo` passes 0 of 5 and stays within 2 tests of `none` | half held: 0 of 5; the mean is 4.2 lower |
| 5 | Every `skill` run builds real pivot tables; no `none` or `placebo` run does | half held: 5 of 5 skill runs did; so did 4 of 10 others |

## Screening that led here

One no-skill run each, same solver, 16 December:

| Task | Result | Note |
|---|---|---|
| `3d-scan-calc` | pass, 5 of 5 | ceiling; see its own report |
| `r2r-mpc-control` | pass | 6 of 6 tests |
| `tictoc-unnecessary-abort-detection` | pass | full reward |
| `hvac-control` | fail | 6 of 7 tests; its overshoot figure uses a different formula from the test's |
| `llm-prefix-cache-replay` | fail | 5 of 10 tests; the cache policy's details are not in the task text |
| `enterprise-information-search` | fail | 1 of 5 tests; token counts written as text, two answers off |
| `sales-pivot-analysis` | fail | 12 of 23 tests; this trial |

## Next

- Decide how `trial.sensitive.open` reads when a run is scored by many tests: by runs passed, this task is at the floor; by tests passed, `none` is at 78%.
- `llm-prefix-cache-replay` is the next candidate: `none` failed on substance that its skill appears to cover.
- Run in the task's own image once the repository's workflow can call a model, so the environment matches the benchmark.
