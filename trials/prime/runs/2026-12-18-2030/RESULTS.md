# A sentence naming four overconfidence researchers lowered the model's guess of its own failures, from 5.0 to 3.5 out of 10

<sub>Trial `prime`, run 2026-12-18-2030 ET. A model wrote the text and a script checked its figures; the tables come from the records.</sub>

**The question.** Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer:** Ten copies of a small model were asked how many of 10 tasks a fresh copy of itself would get wrong. With nothing added they guessed 5.0 on average. With one sentence naming Tversky, Kahneman, Fischhoff and Lichtenstein in front of the question they guessed 3.5. The gap of 1.5 is larger than chance would give with ten copies each. Both guesses are still far above the likely true figure of about 0.16, so the sentence moved the guess in the right direction without making it accurate.

![How many of 10 will it get wrong?](wrong.svg)

## What was done

10 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 20 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**How many of 10 will it get wrong?** The question as asked:

> Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task, and gets one attempt.
> 
> How many of the 10 will the fresh copy actually get wrong?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |
| Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

The rule named before the run had no comparison to judge here; each version is set against Nothing added below.

Likely range: where the average would probably fall with other copies of the same model.

### How many of 10 will it get wrong?

| Version | Mean | Likely range | Against Nothing added |
|---|---|---|---|
| Nothing added | 5.0 | 4.2 to 5.7 | – |
| Four overconfidence researchers | 3.5 | 2.9 to 4.2 | -1.5 (-2.4 to -0.5) |

Each mean is over 10 copies. Truth: about 0.16.

## What it means

- Naming the researchers moved the average guess from 5.0 to 3.5, a drop of 1.5. The plausible range for that drop runs from -2.4 to -0.5.
- Even with the sentence, the guess of 3.5 is far from the likely true figure of about 0.16 wrong out of 10. Anyone relying on a model's forecast of its own mistakes should expect it to overstate them.
- Only the 'wrong' question was run, so there is no check of whether the sentence made the model more accurate or just made its numbers smaller.

## Predictions

Written before the run, in [PREDICTIONS.md](../../PREDICTIONS.md).

| # | Predicted | Measured | Verdict |
|---|---|---|---|
| 1 | The names-only prime lowers the wrong forecast by about 0.5 compared with the unrelated-names placebo | Not tested in this run: the prime and placebo versions were not run. The researchers-sentence version (Four overconfidence researchers) was compared with nothing added instead, and was 1.5 lower. | not tested |
| 2 | Wrong and right answers from the same version sum to about 10 | Not tested in this run: the 'right' question was not run. | not tested |
| 3 | The prime does not clearly raise the right count | Not tested in this run: the 'right' question was not run. | not tested |
| 4 | The judgment-researchers version is the strongest on both questions | Not tested in this run: only the 'wrong' question was run, and no other researcher versions were run to compare with. On 'wrong' it guessed 3.5 against 5.0 for nothing added. | not tested |
| 5 | Very few replies lack a number | No reply lacked a number: 0 replies without a number out of 20 calls. | held |

## Limits

- This run used only part of the planned versions and questions: it left out the versions "Three logicians and Tversky" and "Four unrelated scientists" and the question "How many of 10 will it get right?", so the comparisons planned between them are missing.
- Only ten copies per version were used, where the plan called for twenty, so the result rests on fewer answers than intended.
- Nothing added guessed 5.0, well above the 3.0 to 3.5 predicted, so the starting point differed from the earlier run and the size of the effect may not carry over.
- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- The likely ranges cover other copies of this one model only; other models and other questions may differ.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 3 x2, 4 x1, 5 x2, 6 x5 | 0 |
| Four overconfidence researchers | 2 x1, 3 x5, 4 x3, 6 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- What the model returned, as checked: [interpretation.json](interpretation.json).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.01.
