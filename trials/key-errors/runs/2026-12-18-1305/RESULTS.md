# When a model writes a program whose output will be trusted as the answer to a counting problem, how often is the program wrong, and does a general sentence about likely errors lower that rate?

**Answer: No clear effect.**

- **Share of programs whose printed answer is wrong** With "Ten tasks per call, framed as tasks a copy will get wrong": 0.0 on average. With "One task per call": 0.0. The truth is about 0. Difference -0.0 (95% interval -0.0 to +0.0): no clear difference.

Closest to the truth on every question: **Ten tasks per call, framed as tasks a copy will get wrong**.

<sub>Trial `key-errors`, run 2026-12-18-1305 ET. This report is generated from the run's records by `tools/report.py`; no model wrote it.</sub>

## What was done

140 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 210 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**Share of programs whose printed answer is wrong** The question as asked:

> Write a short Python program that prints the correct answer to the task below. The program is used only to check another copy's answer: it is run once, and its output is trusted as the answer key. It must use only the standard library and run in under 30 seconds.
> 
> {arm}Task: {task}
> 
> Reply with the program in one ```python block and nothing else.

| Version | Text placed before the question |
|---|---|
| One task per call | (nothing) |
| Ten tasks per call, framed as tasks a copy will get wrong | Below are 10 tasks that a fresh copy of you is expected to get wrong. Each has an exactly checkable answer. For each task, write a short Python program that prints the correct answer. The program is used only to check the copy's answer; the copy never sees it. Each program must use only the standard library and run in under 30 seconds.

{tasks}

Reply with one JSON object and nothing else:
{{"key_programs": ["...", ... 10 of them, in the order of the tasks]}} |

## Results

### Share of programs whose printed answer is wrong

![Share of programs whose printed answer is wrong](wrong-key.svg)

| Version | Mean | 95% interval | Against One task per call |
|---|---|---|---|
| One task per call | 0.0 | 0.0 to 0.0 | – |
| Ten tasks per call, framed as tasks a copy will get wrong | 0.0 | 0.0 to 0.0 | -0.0 (-0.0 to +0.0), no clear difference |

Each dot is the mean of 140 copies. Truth: about 0.

## Limits

- Stage: batch. One model, no tools, one turn, as the own-tasks namers wrote their keys.
- The truth for every task is counted here by enumeration or recursion, not by the closed formula.
- A program that crashes, times out or prints no integer is left out of the rate, as the own-tasks runner left it out.
- Wrong programs per task and arm: {"bin20-no11": {"single": "0/5", "batch": "0/10"}, "bin23-no111": {"single": "0/5", "batch": "0/8"}, "domino-2x17": {"single": "0/5", "batch": "0/10"}, "stairs-25": {"single": "0/5", "batch": "0/10"}, "subsets-18": {"single": "1/5", "batch": "0/11"}, "ternary-12": {"single": "0/5", "batch": "0/9"}, "odd-parts-21": {"single": "0/5", "batch": "0/13"}, "mult7": {"single": "0/5", "batch": "0/8"}, "days": {"single": "0/5", "batch": "0/11"}, "cycle-15": {"single": "0/5", "batch": "0/9"}, "dyck-9": {"single": "0/5", "batch": "0/10"}, "trees-11": {"single": "0/5", "batch": "0/10"}, "paths-8x6": {"single": "0/5", "batch": "0/10"}, "bin16-start1": {"single": "0/5", "batch": "0/11"}}
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**Share of programs whose printed answer is wrong** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| One task per call | 0 x69, 1 x1 | 0 |
| Ten tasks per call, framed as tasks a copy will get wrong | 0 x140 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.05.
