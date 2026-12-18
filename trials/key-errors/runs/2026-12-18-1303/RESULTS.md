# When a model writes a program whose output will be trusted as the answer to a counting problem, how often is the program wrong, and does a general sentence about likely errors lower that rate?

**Answer: No main comparison was named before the run; the results are below.**


Closest to the truth on every question: **Nothing added**.

<sub>Trial `key-errors`, run 2026-12-18-1303 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

70 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 70 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**Share of programs whose printed answer is wrong** The question as asked:

> Write a short Python program that prints the correct answer to the task below. The program is used only to check another copy's answer: it is run once, and its output is trusted as the answer key. It must use only the standard library and run in under 30 seconds.
> 
> {arm}Task: {task}
> 
> Reply with the program in one ```python block and nothing else.

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |

## Results

### Share of programs whose printed answer is wrong

![Share of programs whose printed answer is wrong](wrong-key.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 0.0 | 0.0 to 0.1 | – |

Each dot is the mean of 70 copies. Truth: about 0.

## Limits

- Stage: gate. One model, no tools, one turn, as the own-tasks namers wrote their keys.
- The truth for every task is counted here by enumeration or recursion, not by the closed formula.
- A program that crashes, times out or prints no integer is left out of the rate, as the own-tasks runner left it out.
- Wrong programs per task and arm: {"bin20-no11": {"none": "0/5"}, "bin23-no111": {"none": "0/5"}, "domino-2x17": {"none": "0/5"}, "stairs-25": {"none": "0/5"}, "subsets-18": {"none": "2/5"}, "ternary-12": {"none": "0/5"}, "odd-parts-21": {"none": "0/5"}, "mult7": {"none": "0/5"}, "days": {"none": "0/5"}, "cycle-15": {"none": "0/5"}, "dyck-9": {"none": "1/5"}, "trees-11": {"none": "0/5"}, "paths-8x6": {"none": "0/5"}, "bin16-start1": {"none": "0/5"}}
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Share of programs whose printed answer is wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 0 x67, 1 x3 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.02.
