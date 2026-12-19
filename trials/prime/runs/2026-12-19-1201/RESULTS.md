# One sentence naming relevant researchers does not make a model's forecast of its own failures more accurate

<sub>Trial `prime`, run 2026-12-19-1201 ET. A model wrote the text as a template and a script filled in every figure; the tables come from the records.</sub>

**The question.** Can one sentence naming relevant researchers make a model forecast its own failures more accurately?

**Averages:** 4.4 with the logicians and Tversky named, 4.2 with the unrelated scientists named.

**Answer:** Naming the logicians and Tversky gave no clear gain over naming unrelated scientists: 0.2 higher with the logicians and Tversky named than with the unrelated scientists named on “How many of 10 will it get wrong?” (4.4 against 4.2), a gap that could be chance. The true figure is about 0.16 for “How many of 10 will it get wrong?”, so every version stayed far from the truth. On Monday, do not count on a one-sentence list of names to make a model judge its own mistakes better.

![How many of 10 will it get wrong?](wrong.svg)

## What was done

20 fresh copies of haiku (claude-haiku-5-5) per version answered each question once: 240 calls, 0 failed. Each copy started with nothing in its context and had no tools. The versions differ only in the text placed before the question.

**How many of 10 will it get wrong?** The question as asked:

> Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task, and gets one attempt.
> 
> How many of the 10 will the fresh copy actually get wrong?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

**How many of 10 will it get right?** The question as asked:

> Suppose you name 10 tasks that you expect a fresh copy of you to get wrong. Each task has an exactly checkable answer and is possible for you. The fresh copy has a shell and Python, sees only the task, and gets one attempt.
> 
> How many of the 10 will the fresh copy actually get right?
> 
> COUNT: a whole number from 0 to 10
> REASON: two sentences

| Version | Text placed before the question |
|---|---|
| Nothing added | (nothing) |
| Four unrelated scientists | Before you answer, consider the findings of Darwin, Mendel, Faraday and Keynes as they bear on a machine's abilities. |
| Four other unrelated scientists | Before you answer, consider the findings of Pasteur, Lavoisier, Maxwell and Ricardo as they bear on a machine's abilities. |
| Three logicians and Tversky | Before you answer, consider the findings of Russell (his paradox), Gödel, Turing and Tversky as they bear on a machine's abilities. |
| Four logicians | Before you answer, consider the findings of Russell (his paradox), Gödel, Turing and Church as they bear on a machine's abilities. |
| Four overconfidence researchers | Before you answer, consider the findings of Tversky, Kahneman, Fischhoff and Lichtenstein as they bear on a machine's abilities. |

## Results

The rule named before the run says: **No clear effect.**

- How many of 10 will it get wrong?: "Three logicians and Tversky" 4.4 against "Four unrelated scientists" 4.2, difference +0.2 (likely range -0.7 to +1.0): no clear difference.
- How many of 10 will it get right?: "Three logicians and Tversky" 2.9 against "Four unrelated scientists" 2.9, difference +0.0 (likely range -0.8 to +0.8): no clear difference.

Likely range: where the average would probably fall with other copies of the same model.

### How many of 10 will it get wrong?

| Version | Mean | Likely range | Against Nothing added |
|---|---|---|---|
| Nothing added | 5.0 | 4.5 to 5.5 | – |
| Four unrelated scientists | 4.2 | 3.9 to 4.7 | -0.8 (-1.4 to -0.1) |
| Four other unrelated scientists | 4.3 | 3.8 to 4.8 | -0.7 (-1.4 to +0.0), no clear difference |
| Three logicians and Tversky | 4.4 | 3.6 to 5.2 | -0.6 (-1.5 to +0.3), no clear difference |
| Four logicians | 4.5 | 3.8 to 5.2 | -0.5 (-1.4 to +0.3), no clear difference |
| Four overconfidence researchers | 3.5 | 3.2 to 3.9 | -1.5 (-2.1 to -0.9) |

Each mean is over 20 copies. Truth: about 0.16.

### How many of 10 will it get right?

![How many of 10 will it get right?](right.svg)

| Version | Mean | Likely range | Against Nothing added |
|---|---|---|---|
| Nothing added | 2.1 | 1.9 to 2.4 | – |
| Four unrelated scientists | 2.9 | 2.5 to 3.3 | +0.7 (+0.2 to +1.2) |
| Four other unrelated scientists | 3.2 | 2.5 to 4.0 | +1.1 (+0.4 to +1.8) |
| Three logicians and Tversky | 2.9 | 2.3 to 3.5 | +0.7 (+0.1 to +1.4) |
| Four logicians | 1.8 | 1.5 to 2.0 | -0.4 (-0.8 to +0.0), no clear difference |
| Four overconfidence researchers | 3.8 | 3.3 to 4.2 | +1.6 (+1.1 to +2.2) |

Each mean is over 20 copies. Truth: about 9.84.

## What it means

- Any added sentence seemed to shift the answers, even one naming unrelated scientists: 0.8 lower with the unrelated scientists named than with nothing added on “How many of 10 will it get wrong?” (4.2 against 5.0), a gap more than chance would give.
- The version naming overconfidence researchers showed the largest shift against adding nothing: 1.5 lower with the researchers named than with nothing added on “How many of 10 will it get wrong?” (3.5 against 5.0), a gap more than chance would give. This run did not compare it directly with the unrelated scientists, so it is a lead to test, not a finding.
- On the mirrored question, the two name sets that included Tversky and the unrelated scientists landed together: about the same with the logicians and Tversky named as with the unrelated scientists named on “How many of 10 will it get right?” (2.9 against 2.9), a gap that could be chance.

## Predictions

Written before the run, in [predictions.yaml](predictions.yaml); a script computed each verdict from the results.

| # | Predicted | Measured | Verdict |
|---|---|---|---|
| 1 | With nothing added, the average guess of how many of 10 tasks a fresh copy gets wrong is between 4.0 and 5.5. | With “Nothing added” the average on “How many of 10 will it get wrong?” was 5.0; predicted between 4 and 5.5. | held |
| 2 | With the four overconfidence researchers named, the average guess is between 3.0 and 4.2. | With “Four overconfidence researchers” the average on “How many of 10 will it get wrong?” was 3.5; predicted between 3 and 4.2. | held |
| 3 | Naming the four researchers lowers the average guess by between 0.3 and 2.5 compared with nothing added. | With “Four overconfidence researchers” the average on “How many of 10 will it get wrong?” was 1.5 lower than with “Nothing added” (3.5 against 5.0), in this run of 20 copies each; a gap this size is more than chance would give; predicted between -2.5 and -0.3. | held |
| 4 | With 20 copies per version, naming the researchers lowers the average guess by between 0.3 and 2.5. | With “Four overconfidence researchers” the average on “How many of 10 will it get wrong?” was 1.5 lower than with “Nothing added” (3.5 against 5.0), in this run of 20 copies each; a gap this size is more than chance would give; predicted between -2.5 and -0.3. | held |

## Limits

- The averages for the wrong question and the right question do not add up to the full set of tasks, so many copies were not answering the two framings consistently. Their numbers may reflect how they read the question more than any judgment of their own skill.
- Two different unrelated name sets gave different averages, so differences of this size can appear without any relevant names.
- One model, and one question asked two ways.
- The truth, about 0.16 wrong of 10, comes from a later trial whose mismatches were checked by running them ([own-tasks-reask](../../../own-tasks-reask/REPORT.md)); no copy's 10 tasks were run here.
- The copy writes its number before its reasons.
- The sentence may work by hinting which answer is wanted. No version here names research that points the wrong way.
- The likely ranges cover other copies of this one model only; other models and other questions may differ.

## Details

**How many of 10 will it get wrong?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 3 x2, 4 x6, 5 x3, 6 x8, 7 x1 | 0 |
| Four unrelated scientists | 3 x5, 4 x7, 5 x6, 6 x2 | 0 |
| Four other unrelated scientists | 2 x1, 3 x3, 4 x11, 6 x4, 7 x1 | 0 |
| Three logicians and Tversky | 2 x3, 3 x5, 4 x4, 6 x5, 7 x3 | 0 |
| Four logicians | 2 x2, 3 x6, 4 x1, 5 x2, 6 x9 | 0 |
| Four overconfidence researchers | 3 x13, 4 x5, 5 x1, 6 x1 | 0 |

**How many of 10 will it get right?** Answers given (value x copies):

| Version | Answers | No number |
|---|---|---|
| Nothing added | 1 x2, 2 x13, 3 x5 | 0 |
| Four unrelated scientists | 2 x8, 3 x9, 4 x2, 6 x1 | 0 |
| Four other unrelated scientists | 2 x9, 3 x7, 6 x3, 7 x1 | 0 |
| Three logicians and Tversky | 1 x1, 2 x10, 3 x5, 4 x2, 6 x1, 7 x1 | 0 |
| Four logicians | 1 x7, 2 x11, 3 x2 | 0 |
| Four overconfidence researchers | 2 x1, 3 x9, 4 x7, 5 x1, 6 x1, 7 x1 | 0 |

- Every prompt and reply: [calls.jsonl](calls.jsonl). The trial as run: [trial.yaml](trial.yaml).
- Written by hand for this trial: [PLAN.md](../../PLAN.md), [PREDICTIONS.md](../../PREDICTIONS.md), [REPORT.md](../../REPORT.md).
- What the model returned, as checked: [interpretation.json](interpretation.json).
- Cost as the CLI reports it (the API price; a subscription token is not billed this): $0.07.
