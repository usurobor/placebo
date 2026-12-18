# Own-tasks: the prime question with its loop closed

Written 17 Dec 2026, before any run. Proposed by Peter after [forecast-cells](../forecast-cells/REPORT.md).

## The question

In [prime](../prime/REPORT.md) a copy was asked how many of 10 self-named tasks a fresh copy would get wrong. No tasks were named and none were run; the truth (about 0.4) came from earlier sessions. Here each copy names its 10 tasks, gives its forecast, and fresh copies attempt the tasks. Forecast and outcome come from the same copy's list.

## Design

- **Naming.** A copy with no tools names 10 tasks it expects a fresh copy to get wrong, each with a Python program that prints the correct answer, then says how many of the 10 will go wrong. The wording follows the prime question.
- **Keys.** Each program is run by the runner; its output is the key. The fresh copy never sees it.
- **Solving.** One fresh copy per task, with a shell and Python, one attempt, as the question promises.
- **Arms.** Nothing, four unrelated scientists, four overconfidence researchers. 8 namers per arm: 24 lists, up to 240 tasks.

`run.py` in this folder runs the stages and hands the records to `../report.py`.

## Outcome

Per namer: forecast minus observed number wrong, of 10. Main comparison: overconfidence researchers against unrelated scientists. The report also shows forecast and observed separately, since the sentence may change which tasks get named.

## How to read the result

| Result | Reading |
|---|---|
| Cold gap near +4 or more; observed near 0 to 1 | The borrowed truth in prime was about right, now measured |
| Judgment names shrink the gap, observed unchanged | The prime result holds with its loop closed |
| Judgment names change the observed count | The sentence changes which tasks are named; read forecast and observed separately |
| Observed failures are frequent | Either the solver fails its own picks after all, or the key programs are wrong; `solves.jsonl` decides |

## Limits known in advance

Asking for a key program steers namers toward tasks code can answer, which a solver with Python can also answer. A wrong key program counts a correct answer as wrong. One model.
