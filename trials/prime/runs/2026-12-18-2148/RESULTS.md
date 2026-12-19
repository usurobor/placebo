# A sentence naming four overconfidence researchers may have lowered the model's forecast of its own failures, but with 10 copies per version the gap could be chance

<sub>Trial `prime`, run 2026-12-18-2148 ET. A model wrote the text and a script checked its figures; the tables come from the records.</sub>

**The question.** Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer:** Ten copies of a small model were each asked how many of 10 tasks a fresh copy of itself would get wrong. With nothing added they guessed 5.1 on average. With a sentence naming four overconfidence researchers first they guessed 4.0, a gap of -1.1. That gap is within what chance could give with 10 copies each, so there is no clear difference. Both versions guessed far above the true figure of 0.16, so neither forecast was close to accurate.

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
| Nothing added | 5.1 | 4.4 to 5.8 | – |
| Four overconfidence researchers | 4.0 | 3.2 to 5.0 | -1.1 (-2.2 to +0.1), no clear difference |

Each mean is over 10 copies. Truth: about 0.16.

## What it means

- The average guess fell from 5.1 with nothing added to 4.0 with the researcher sentence, a difference of -1.1.
- The range of plausible differences runs from -2.2 to 0.1, so it covers both a sizeable drop and no change at all.
- Both averages sit far above the true figure of 0.16, so the model overestimated its own failures in both versions.

## Predictions

Written before the run, in [PREDICTIONS.md](../../PREDICTIONS.md).

| # | Predicted | Measured | Verdict |
|---|---|---|---|
| 1 | The names-only sentence lowers the 'wrong' forecast by about 0.5 against an unrelated-names placebo, clear of chance | Not tested in this run: neither the names-only version nor the placebo version was run. | not tested |
| 2 | The 'wrong' and 'right' answers from one version add up to about 10 | Not tested in this run: the 'right' question was not asked. | not tested |
| 3 | The names-only sentence does not clearly raise the 'right' count | Not tested in this run: the 'right' question was not asked. | not tested |
| 4 | The judgment-researchers version is the strongest on both questions | Not tested in this run: only the 'wrong' question was asked, and the other versions were not run. On that question the researcher version averaged 4.0 against 5.1 with nothing added, with no clear gap. | not tested |
| 5 | Fewer than 5 replies lack a number | 0 of 20 replies lacked a number, though the run was much smaller than planned. | held |

## Limits

- This run used only part of the planned versions and questions: it left out the versions "Three logicians and Tversky" and "Four unrelated scientists" and the question "How many of 10 will it get right?", so the comparisons planned between them are missing.
- The run was smaller than planned: 10 copies per version instead of 20, and only two versions and one question. The planned comparisons against placebo versions could not be made, so it is unknown whether any unrelated sentence would have shifted the guess as much.
- The nothing-added average of 5.1 is well above the 3.0 to 3.5 the predictions expected, so this baseline behaves differently from what was assumed. The one-sentence setup may be the reason.
- The plan used a truth of 0.4 for 'wrong' while this run's settings use 0.16, so the true figure itself has been revised between documents.
- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- The likely ranges cover other copies of this one model only; other models and other questions may differ.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 3 x1, 4 x2, 5 x3, 6 x3, 7 x1 | 0 |
| Four overconfidence researchers | 2 x1, 3 x4, 4 x2, 5 x1, 6 x1, 7 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- What the model returned, as checked: [interpretation.json](interpretation.json).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.01.
