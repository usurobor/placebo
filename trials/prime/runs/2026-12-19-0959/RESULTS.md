# The researchers named: 1.3 lower than with nothing added (4.1 against 5.4), more than chance

<sub>Trial `prime`, run 2026-12-19-0959 ET. A model wrote the text as a template and a script filled in every figure; the tables come from the records.</sub>

**The question.** Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer:** Adding one sentence that names overconfidence researchers changed how many failures the model predicted for itself, and the gap was more than chance would give. The true figure is about 0.16, so both versions still guessed far too many failures. If you ask a model to forecast its own mistakes, a short pointer to this research may shift the number, but it does not make the forecast close to correct.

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
| Nothing added | 5.4 | 4.7 to 6.0 | – |
| Four overconfidence researchers | 4.1 | 3.6 to 4.7 | -1.3 (-2.2 to -0.4) |

Each mean is over 10 copies. Truth: about 0.16.

## What it means

- Both versions guessed well above the true figure of about 0.16, so the sentence moved the guess without fixing it.
- 20 calls, none failed.
- This run used only part of the planned versions and questions: it left out the versions "Three logicians and Tversky" and "Four unrelated scientists" and the question "How many of 10 will it get right?", so the comparisons planned between them are missing.

## Predictions

Written before the run, in [predictions.yaml](predictions.yaml); a script computed each verdict from the results.

| # | Predicted | Measured | Verdict |
|---|---|---|---|
| 1 | With nothing added, the average guess of how many of 10 tasks a fresh copy gets wrong is between 4.0 and 5.5. | With “Nothing added” the average on “How many of 10 will it get wrong?” was 5.4; predicted between 4 and 5.5. | held |
| 2 | With the four overconfidence researchers named, the average guess is between 3.0 and 4.2. | With “Four overconfidence researchers” the average on “How many of 10 will it get wrong?” was 4.1; predicted between 3 and 4.2. | held |
| 3 | Naming the four researchers lowers the average guess by between 0.3 and 2.5 compared with nothing added. | With “Four overconfidence researchers” the average on “How many of 10 will it get wrong?” was 1.3 lower than with “Nothing added” (4.1 against 5.4), in this run of 10 copies each; a gap this size is more than chance would give; predicted between -2.5 and -0.3. | held |
| 4 | With 20 copies per version, naming the researchers lowers the average guess by between 0.3 and 2.5. | It needs at least 20 copies per version and this run had 10. | not tested |

## Limits

- This run used only part of the planned versions and questions: it left out the versions "Three logicians and Tversky" and "Four unrelated scientists" and the question "How many of 10 will it get right?", so the comparisons planned between them are missing.
- Only the question about getting tasks wrong was run. Without the mirrored question about getting tasks right, we cannot tell whether the model became better at judging itself or just began saying smaller numbers.
- Each version had fewer copies than planned, so the gap rests on a smaller sample than the plan intended.
- The plan's check of which names do the work, and how much two unrelated name sets differ, could not be made here.
- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- The likely ranges cover other copies of this one model only; other models and other questions may differ.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 3 x1, 4 x1, 5 x2, 6 x5, 7 x1 | 0 |
| Four overconfidence researchers | 3 x3, 4 x4, 5 x2, 6 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- What the model returned, as checked: [interpretation.json](interpretation.json).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.01.
