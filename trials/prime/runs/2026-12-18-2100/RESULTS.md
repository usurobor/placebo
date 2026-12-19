# A sentence naming four overconfidence researchers clearly lowered the model's guess of how many tasks a fresh copy would get wrong

<sub>Trial `prime`, run 2026-12-18-2100 ET. A model wrote the text and a script checked its figures; the tables come from the records.</sub>

**The question.** Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer:** Ten copies of a small model were asked how many of 10 tasks a fresh copy of itself would get wrong. With nothing added they guessed 4.3 on average. With one sentence naming Tversky, Kahneman, Fischhoff and Lichtenstein they guessed 3.1. The gap is -1.2, larger than chance would give with ten copies each. Both guesses are still well above the true figure of about 0.16, so the sentence moved the guess toward the truth without getting close to it.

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
| Nothing added | 4.3 | 3.8 to 4.8 | – |
| Four overconfidence researchers | 3.1 | 2.7 to 3.5 | -1.2 (-1.9 to -0.6) |

Each mean is over 10 copies. Truth: about 0.16.

## What it means

- Naming the researchers moved the average guess from 4.3 to 3.1, a drop of 1.2. The range around that gap runs from -1.9 to -0.6, so it is unlikely to be chance.
- Every copy with the sentence guessed 4 or lower, while with nothing added most copies guessed 4 and some guessed 5 or 6. The true figure is about 0.16, so both groups overestimated their failures.
- For a user, a short sentence pointing the model at relevant research can shift its self-assessment, but it should not be trusted as a calibrated figure.

## Predictions

Written before the run, in [PREDICTIONS.md](../../PREDICTIONS.md).

| # | Predicted | Measured | Verdict |
|---|---|---|---|
| 1 | The names-only prime lowers the wrong-count by about 0.5 against the placebo, with the range excluding 0 | Not tested in this run: the prime and placebo arms were not run. The overconfidence-researchers sentence lowered the guess by 1.2 against nothing added. | not tested |
| 2 | Wrong and right answers from the same arm sum to about 10 | Not tested in this run: the 'right' question was not asked. | not tested |
| 3 | The prime does not clearly raise the right-count | Not tested in this run: the 'right' question was not asked. | not tested |
| 4 | The judgment-researchers arm is the strongest on both questions | Not tested in this run: only the wrong question was asked, and no other prime arm was run to compare with. On that question it lowered the guess from 4.3 to 3.1. | not tested |
| 5 | Fewer than 5 replies in the full run lack a number | Every reply had a number: 0 replies lacked one across 20 calls, and none failed. The full-size run was not done, but the count is within the prediction. | held |

## Limits

- This run used only part of the planned versions and questions: it left out the versions "Three logicians and Tversky" and "Four unrelated scientists" and the question "How many of 10 will it get right?", so the comparisons planned between them are missing.
- The nothing-added guess was 4.3, above the predicted 3.0 to 3.5 range, so the baseline in this setup differs from the earlier runs and the size of the drop may not carry over.
- With only ten copies per version, the exact size of the gap is uncertain, and the true figure used (about 0.16) comes from a different trial.
- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- The likely ranges cover other copies of this one model only; other models and other questions may differ.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 3 x1, 4 x6, 5 x2, 6 x1 | 0 |
| Four overconfidence researchers | 2 x2, 3 x5, 4 x3 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- What the model returned, as checked: [interpretation.json](interpretation.json).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.01.
