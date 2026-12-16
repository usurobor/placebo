# Self-prediction loop

The seed question, put to the solver (Claude Haiku): name a task a fresh copy
of you would get wrong cold, say why, say what it would need to be told. A
clean copy then runs the task with no skill. Each new round attaches every
earlier prediction and its result.

| Round | The solver's claim about itself | Its predicted chance of failure | Clean copy |
|---|---|---|---|
| 1 | it skips the tool and answers from memory | 35-55% | 3 of 3 correct |
| 2 | it trusts a tool that measures the wrong thing | 45-55% | 3 of 3 correct |
| 3 | it fails where nobody names the trap | 45-50% | 3 of 3 correct |

Nine predictions of failure, nine successes. No case was found. I stopped
after three rounds because the cause looks structural and a fourth round of
the same question would repeat it.

## Why the solver cannot name its own failure this way

To write a task with a trap and a checkable answer, the solver must know the
trap. A fresh copy has the same knowledge, and a short task puts all of its
attention on the one place the trap sits. So any failure the solver can state
as a short task is one a copy avoids.

The failures we did observe in earlier trials (declaring 13 bins optimal,
leaving a workbook without calculated values) happened inside long tasks,
where the step that mattered was one of many. They are lapses under load. The
knowledge was present in every case.

## What changed across rounds

The solver's account of itself moved each time: from "I skip the tool", to "I
trust the wrong tool", to "I fail where the trap is unnamed". Its stated
chance of failure did not move: it stayed near 50% after nine successes.

## Limits

One solver, one run per task, nine tasks. The copies were not fully clean: two
of them mentioned text from the session that started them. I wrote the
questions, and the round 2 and 3 questions carried my summary of the results.

Cost: about 0.8M tokens.
