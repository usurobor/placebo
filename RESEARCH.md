# How we got here

The path from the first question to the present one, told with hindsight. Only the steps that changed the direction are here.

## 1. Do skills work?

The project began in December 2026 with a first trial: three instructions for the same task scored 6.0, 10.0 and 12.3 out of 15, and the most detailed one came second ([the README of that time](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/README.md)). Reading a skill did not tell us whether it works. So we built a controlled trial with a placebo arm: text of the same length and shape, without the content.

## 2. The model kept succeeding without help

On benchmark tasks and on cases we built ourselves, the model with no skill mostly got the task right: 5 of 5 on one benchmark task ([3d-scan-calc](trials/skillsbench-3d-scan-calc/REPORT.md)), and 36 of 36, 18 of 18, 24 of 32 and 36 of 36 on four built cases ([own-cases](trials/own-cases/README.md)). A skill has little to add where almost nothing fails.

## 3. Where a skill seemed to work, the task was at fault

One skill took a spreadsheet task from 0 of 10 to 4 of 5 ([protein-expression-analysis](trials/skillsbench-protein-expression-analysis/REPORT.md)). The formulas had been right all along; the test read stored values. On another task the test file itself was wrong ([own-case-relation-testing](trials/own-case-relation-testing/REPORT.md)). We learned to ask first whether the task is fair and whether the scorer decides the result.

## 4. So we asked the model where it fails

It named tasks and expected to fail about 30% of them. It failed about 4% ([self-prediction](trials/self-prediction/README.md)). The first failure we could reproduce was in what the model says about itself, while its work was sound. This changed the question from "does a skill help?" to "where does the model fail at something it can do?"

## 5. The copies had to be clean

Those runs were launched from a working session, and its context reached every copy. We moved the trials to a workflow where each call starts fresh. The result held: asked how many of 10 hard tasks it would get wrong, the model says 5.0 ([prime](trials/prime/REPORT.md)), where the truth turned out to be 0.16 once the answer keys were audited ([own-tasks-reask](trials/own-tasks-reask/REPORT.md)).

## 6. First failure: too gloomy about tasks it can do

Shown a task it never gets wrong, the model forecasts a wrong answer 80% of the time ([forecast-cells](trials/forecast-cells/REPORT.md)). Naming researchers, restating the task and writing out the procedure changed nothing. In the next trial, where the same baseline came out at 79, its own track record brought it down to 31 ([forecast-record](trials/forecast-record/REPORT.md)).

## 7. Second failure: it fills the shape of the request

Having the model write its tasks before forecasting cut the forecast from 5.0 to 2.3 ([own-tasks-reask](trials/own-tasks-reask/REPORT.md)). That pointed at the request itself. Asked for exactly ten tasks it would fail, it names ten and expects to pass nearly all of them; allowed "or none", it names about one ([own-tasks-free](trials/own-tasks-free/REPORT.md)).

## 8. A lead: an error it can name

Checking the answer keys the model had written for those tasks turned up wrong ones. Asked to write such a key, it got 10 of 50 wrong. Asked first to name its most likely error, 0 of 50 (two versions pooled; [key-errors](trials/key-errors/REPORT.md)). This is the first failure found in the work itself. It rests on one problem, so it is a lead and not yet a pattern.

## 9. The repository was rebuilt around the failures

On 18 December the purpose became what the path had already made it: reproducible failures on tasks the model can do, and what makes the model get them right. [CRITERIA.md](CRITERIA.md) says what stays. [FINDINGS.md](FINDINGS.md) holds the two patterns and the lead. Next comes repeating each on other tasks and models, and checking that each fix travels.
