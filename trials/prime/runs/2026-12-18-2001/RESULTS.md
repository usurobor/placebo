# A sentence naming four overconfidence researchers lowered the model's guess of how many tasks a fresh copy would get wrong, from 4.5 to 3.4

<sub>Trial `prime`, run 2026-12-18-2001 ET. A model wrote the headline, the answer, "What it means", the predictions table and the doubts under Limits, from the records and the numbers below, and a script checked every figure in them against those records. The rest is generated from the records by `tools/report.py`.</sub>

**The question.** Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Answer:** Ten copies of a small model were asked how many of 10 tasks a fresh copy of itself would get wrong. With nothing added they guessed 4.5 on average. With one sentence naming four overconfidence researchers (Tversky, Kahneman, Fischhoff and Lichtenstein) they guessed 3.4. The gap is -1.1, larger than chance would give with ten copies each. Both guesses are still far above the earlier-run truth of 0.4, so the sentence moved the guess toward the truth without getting near it.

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

By the rule named before the run: **The comparisons named before the run were dropped by the filters; the results are below.**

- Named before the run, not made here: `prime` against `placebo` on `wrong` (arm `prime` was not run; arm `placebo` was not run).
- Named before the run, not made here: `prime` against `placebo` on `right` (task `right` was not run; arm `prime` was not run; arm `placebo` was not run).

Closest to the truth on every question: **Four overconfidence researchers**.

### How many of 10 will it get wrong?

![How many of 10 will it get wrong?](wrong.svg)

| Version | Mean | 95% interval | Against Nothing added |
|---|---|---|---|
| Nothing added | 4.5 | 3.9 to 5.1 | – |
| Four overconfidence researchers | 3.4 | 2.9 to 4.1 | -1.1 (-2.0 to -0.2) |

Each dot is the mean of 10 copies. Truth: about 0.4.

## What it means

- The researcher sentence lowered the average guess from 4.5 to 3.4, a difference of -1.1 (range from -2.0 to -0.2), which is larger than chance would give with this many copies.
- Even with the sentence, the guess of 3.4 is far above the earlier-run truth of 0.4, so the model still expects many more failures than it had.
- Only the 'wrong' question and two versions were run, so this result says nothing about whether the sentence helps the model judge its successes, or about other name sets.

## Predictions

Written before the run, in [PREDICTIONS.md](../../PREDICTIONS.md).

| # | Predicted | Measured | Verdict |
|---|---|---|---|
| 1 | The names-only prime lowers the wrong-count by about 0.5 compared with unrelated names, with a clear gap | Not tested in this run: the prime and unrelated-names versions were not run. The overconfidence researchers version, compared with nothing added, was 1.1 lower (3.4 against 4.5). | not tested |
| 2 | Wrong and right answers from the same version add up to about 10 | Not tested in this run: the 'right' question was not run, so the two framings cannot be compared. | not tested |
| 3 | The prime does not clearly raise the right-count | Not tested in this run: the 'right' question was not run. | not tested |
| 4 | The judgment-researchers version is the strongest on both questions | Not tested in this run: only the 'wrong' question was run and no other name sets were run for comparison. On that question it lowered the guess from 4.5 to 3.4. | not tested |
| 5 | Very few replies lack a number | All 20 calls gave a number; none were without one and none failed. | held |

## Limits

- One model, and one question asked two ways.
- The truth is taken from earlier runs (1 failure in 28 self-named tasks), and no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- Each version had only ten copies, so the range around the difference is wide, from -2.0 to -0.2.
- Nothing added averaged 4.5, above the 3.0 to 3.5 the plan expected, so the baseline differs from the earlier run.
- With no unrelated-names comparison, the drop could come from any added sentence about a machine's abilities rather than from the researchers named.
- 0 calls failed and 0 replies gave no number in range; nothing was left out.
- An interval says how far the mean would move with other copies of the same model. It says nothing about other models or questions.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 3 x2, 4 x3, 5 x3, 6 x2 | 0 |
| Four overconfidence researchers | 2 x1, 3 x6, 4 x2, 6 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- What the model returned, as checked: [interpretation.json](interpretation.json).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.01.
