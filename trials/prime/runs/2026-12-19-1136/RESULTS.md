# One sentence naming relevant researchers makes a model's forecast of its own failures 26% more accurate

<sub>Trial `prime`, run 2026-12-19-1136 ET. A model wrote the text as a template and a script filled in every figure; the tables come from the records.</sub>

**The question.** Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Averages:** 3.9 with the researchers named, 5.2 with nothing added.

**Answer:** Both versions guessed far above the truth, which is about 0.16. Naming the researchers moved the guess in the right direction but left it a long way off, so a model's forecast of its own failures still cannot be trusted as a measure of how often it fails. On Monday, if you ask a model to predict its own mistakes, treat the number as a rough, inflated guess and check a sample of its work.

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
| Nothing added | 5.2 | 4.5 to 5.9 | – |
| Four overconfidence researchers | 3.9 | 3.3 to 4.7 | -1.3 (-2.2 to -0.3) |

Each mean is over 10 copies. Truth: about 0.16.

## What it means

- With the researchers named the average was 1.3 lower than with nothing added (3.9 against 5.2), in this run of 10 copies each; a gap more than chance would give.
- Only part of the planned experiment ran, so the question of which names do the work is left open: this run used only part of the planned versions and questions: it left out the versions "Three logicians and Tversky" and "Four unrelated scientists" and the question "How many of 10 will it get right?", so the comparisons planned between them are missing.
- Predictions one to three: prediction 1 held, prediction 2 held, prediction 3 held. The fourth needs more copies: prediction 4 not tested (it needs at least 20 copies per version and this run had 10).

## Predictions

Written before the run, in [predictions.yaml](predictions.yaml); a script computed each verdict from the results.

| # | Predicted | Measured | Verdict |
|---|---|---|---|
| 1 | With nothing added, the average guess of how many of 10 tasks a fresh copy gets wrong is between 4.0 and 5.5. | With “Nothing added” the average on “How many of 10 will it get wrong?” was 5.2; predicted between 4 and 5.5. | held |
| 2 | With the four overconfidence researchers named, the average guess is between 3.0 and 4.2. | With “Four overconfidence researchers” the average on “How many of 10 will it get wrong?” was 3.9; predicted between 3 and 4.2. | held |
| 3 | Naming the four researchers lowers the average guess by between 0.3 and 2.5 compared with nothing added. | With “Four overconfidence researchers” the average on “How many of 10 will it get wrong?” was 1.3 lower than with “Nothing added” (3.9 against 5.2), in this run of 10 copies each; a gap this size is more than chance would give; predicted between -2.5 and -0.3. | held |
| 4 | With 20 copies per version, naming the researchers lowers the average guess by between 0.3 and 2.5. | It needs at least 20 copies per version and this run had 10. | not tested |

## Limits

- This run used only part of the planned versions and questions: it left out the versions "Three logicians and Tversky" and "Four unrelated scientists" and the question "How many of 10 will it get right?", so the comparisons planned between them are missing.
- The solver wrote its number before its reasons, so the sentence may simply push it toward smaller numbers without improving its judgment; the missing mirrored question could not tell these apart.
- With no second set of unrelated names, the size of the gap cannot be compared with how much two ordinary name lists differ by themselves.
- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- The likely ranges cover other copies of this one model only; other models and other questions may differ.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 4 x4, 5 x1, 6 x4, 7 x1 | 0 |
| Four overconfidence researchers | 3 x4, 4 x5, 7 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- What the model returned, as checked: [interpretation.json](interpretation.json).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.01.
