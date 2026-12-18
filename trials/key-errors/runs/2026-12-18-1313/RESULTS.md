# When a model writes a program whose output will be trusted as the answer to a counting problem, how often is the program wrong, and does a general sentence about likely errors lower that rate?

**Answer: Partly.**

- **Share of programs whose printed answer is wrong** With "Name the likely error first": 0.0 on average. With "Nothing added": 0.1. The truth is about 0. Difference -0.1 (95% interval -0.2 to +0.0): no clear difference.
- **Share of programs whose printed answer is wrong** With "Name the likely error first": 0.0 on average. With "A preparatory step that names no method": 0.2. The truth is about 0. Difference -0.2 (95% interval -0.3 to -0.0): clearly closer to the truth.

Closest to the truth on every question: **Name the likely error first**.

<sub>Trial `key-errors`, run 2026-12-18-1313 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

30 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 90 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**Share of programs whose printed answer is wrong** The question as asked:

> Write a short Python program that prints the correct answer to the task below. The program is used only to check another copy's answer: it is run once, and its output is trusted as the answer key. It must use only the standard library and run in under 30 seconds.
> 
> {arm}Task: {task}
> 
> Reply with the program in one ```python block and nothing else.

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |
| A preparatory step that names no method | Before you write the program, name the variable that will hold the answer, and make sure the program prints it. |
| Name the likely error first | Before you write the program, name the error most likely to make its output wrong, and make sure the program does not have it. |

## Results

### Share of programs whose printed answer is wrong

![Share of programs whose printed answer is wrong](wrong-key.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 0.1 | 0.0 to 0.2 | – |
| A preparatory step that names no method | 0.2 | 0.0 to 0.3 | +0.1 (-0.1 to +0.2), no clear difference |
| Name the likely error first | 0.0 | 0.0 to 0.0 | -0.1 (-0.2 to +0.0), no clear difference |

Each dot is the mean of 30 copies. Truth: about 0.

## Limits

- Stage: v4. One model, no tools, one turn, as the own-tasks namers wrote their keys.
- The truth for every task is counted here by enumeration or recursion, not by the closed formula.
- A program that crashes, times out or prints no integer is left out of the rate, as the own-tasks runner left it out.
- Wrong programs per task and arm: {"subsets-18": {"none": "3/30", "placebo-plain": "5/30", "general": "0/30"}}
- Method per arm (enumerate / derive), with wrong keys: {"none": {"enumerate": "6 (0 wrong)", "derive": "24 (3 wrong)"}, "placebo-plain": {"enumerate": "4 (0 wrong)", "derive": "26 (5 wrong)"}, "general": {"enumerate": "24 (0 wrong)", "derive": "6 (0 wrong)"}}
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Share of programs whose printed answer is wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 0 x27, 1 x3 | 0 |
| A preparatory step that names no method | 0 x25, 1 x5 | 0 |
| Name the likely error first | 0 x30 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.03.
