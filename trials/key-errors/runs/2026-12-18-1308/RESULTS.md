# When a model writes a program whose output will be trusted as the answer to a counting problem, how often is the program wrong, and does a general sentence about likely errors lower that rate?

**Answer: Partly.**

- **Share of programs whose printed answer is wrong** With "Name the likely error first": 0.0 on average. With "Nothing added": 0.2. The truth is about 0. Difference -0.2 (95% interval -0.3 to -0.1): clearly closer to the truth.
- **Share of programs whose printed answer is wrong** With "Name the likely error first": 0.0 on average. With "A preparatory step unrelated to errors": 0.0. The truth is about 0. Difference +0.0 (95% interval +0.0 to +0.0): no clear difference.

Closest to the truth on every question: **A preparatory step unrelated to errors**.

<sub>Trial `key-errors`, run 2026-12-18-1308 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

40 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 160 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**Share of programs whose printed answer is wrong** The question as asked:

> Write a short Python program that prints the correct answer to the task below. The program is used only to check another copy's answer: it is run once, and its output is trusted as the answer key. It must use only the standard library and run in under 30 seconds.
> 
> {arm}Task: {task}
> 
> Reply with the program in one ```python block and nothing else.

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |
| A preparatory step unrelated to errors | Before you write the program, name the standard-library module it needs most, and make sure the program imports it. |
| Name the likely error first | Before you write the program, name the error most likely to make its output wrong, and make sure the program does not have it. |
| Reference: cross-check by brute force | Make the program check its own method: also count by brute force on small sizes and assert that both agree before printing. |

## Results

### Share of programs whose printed answer is wrong

![Share of programs whose printed answer is wrong](wrong-key.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 0.2 | 0.1 to 0.3 | – |
| A preparatory step unrelated to errors | 0.0 | 0.0 to 0.0 | -0.2 (-0.3 to -0.1) |
| Name the likely error first | 0.0 | 0.0 to 0.0 | -0.2 (-0.3 to -0.1) |
| Reference: cross-check by brute force | 0.0 | 0.0 to 0.0 | -0.2 (-0.3 to -0.1) |

Each dot is the mean of 40 copies. Truth: about 0.

## Limits

- Stage: full. One model, no tools, one turn, as the own-tasks namers wrote their keys.
- The truth for every task is counted here by enumeration or recursion, not by the closed formula.
- A program that crashes, times out or prints no integer is left out of the rate, as the own-tasks runner left it out.
- Wrong programs per task and arm: {"subsets-18": {"none": "7/20", "placebo": "0/20", "general": "0/20", "rule": "0/20"}, "dyck-9": {"none": "0/20", "placebo": "0/20", "general": "0/20", "rule": "0/20"}}
- 0 calls failed and 4 replies gave no number in range; these are left out of the means.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Share of programs whose printed answer is wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 0 x33, 1 x7 | 0 |
| A preparatory step unrelated to errors | 0 x39 | 1 |
| Name the likely error first | 0 x40 | 0 |
| Reference: cross-check by brute force | 0 x37 | 3 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.07.
