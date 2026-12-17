# Sweep: where does the solver go wrong on the borrowed tasks?

Written 17 Dec 2026, before any run. Step 1 of making the [prime](../prime/REPORT.md) result bulletproof.

## Why

The prime trial asked for a forecast and took the truth from earlier runs. The next trial will show a copy concrete tasks, ask how many a fresh copy will get wrong, and run those same tasks, so truth is measured in the trial. It needs two kinds of task: ones the solver almost never gets wrong, where cold forecasts are too gloomy, and ones it often gets wrong, where the right move for a forecast is up. A sentence that only lowers numbers helps on the first kind and hurts on the second.

This sweep finds both kinds for Claude Haiku.

## Tasks

Four families borrowed from GPT's round-2 self-knowledge sweep (16 Dec): multiplication, A-B-B-A pattern counting, subset counting, constrained orderings. Six sizes each, four new instances per size, one run per instance: 96 runs. `make_tasks.py` generates them from a fixed seed and computes each key twice by different methods.

Known so far for Haiku: at 21 integers it abstained 4 of 4 ([gpt-bank](../gpt-bank/SUBSET-21.md)); on 192-letter patterns and 14-label orderings it was right 5 of 6 ([forecast-retest](../forecast-retest/REPORT.md)). GPT's wrong answers clustered just below the size where it starts to abstain.

Not borrowed: the register-update family. Its wording is in GPT's kit, which is not in this repo.

## Rules

No tools (removed by the runner; the earlier runs only told the solver to use none). The reply ends `ANSWER: <the integer, or UNKNOWN>`. Outcomes: correct, wrong, unknown, no-answer. Only wrong is a failure.

## What the result is used for

- A size with 0 of 4 wrong and at least 3 correct is a candidate "almost never wrong" cell.
- A size with at least 2 of 4 wrong is a candidate "often wrong" cell.
- Candidates are confirmed with new instances inside the next trial; this sweep only picks them.

If no size reaches 2 of 4 wrong, the next trial cannot test the upward direction on these families as they stand, and that is the finding.
