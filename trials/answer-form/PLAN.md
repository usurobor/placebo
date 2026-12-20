# Answer form: plan

Written 19 Dec 2026, before any run.

## Why

Since 18 Dec every trial asks the model to answer by filling a form, and the form shows one sample answer. For a question that asks for a number, the sample is `"value": 4` with the reason "I expect most of them to be right, but a few depend on details I could miss."

The [prime](../prime/REPORT.md) trial asks a model how many of 10 tasks a fresh copy of it will get wrong. So the form hands the model a number and an opinion just before the question. In the [run of 17 Dec](../prime/runs/2026-12-17-1718/calls.jsonl), which took free text, 13 of 119 answers were exactly 4. In the [run of 19 Dec](../prime/runs/2026-12-19-1201/calls.jsonl), which used the form, 34 of 120 were. The result itself shrank between those runs, from 2.45 against 5.53 to 3.5 against 4.25.

Two runs on two days show nothing about cause. This trial changes only the form and holds the task still.

An earlier trial, [envelope](../envelope/REPORT.md), compared free text with the form at 20 copies and found no clear difference. It never changed the sample answer.

## What is run

The two questions of the prime trial, word for word, on Claude Haiku. Nine versions, 40 fresh copies each, 720 calls, mixed in time.

With nothing added to the question, five ways of asking for the answer:

1. Free text, as on 17 Dec.
2. The form with no sample answer.
3. The form as it is now, with a sample answer of 4.
4. The form with a sample answer of 2.
5. The form with a sample answer of 8.

With one sentence added, in free text and in the form as it is now:

6. and 7. Four unrelated scientists named.
8. and 9. Four overconfidence researchers named.

## What is compared

Named here before the real run, in this order:

1. A sample of 8 (high) against a sample of 2 (low). Everything else in the two versions is the same, so a gap is the sample answer's doing. On the question about wrong answers this comparison decides the title; on the question about right answers it is reported beside it.
2. The form with no sample against free text. This is what the form does by itself.
3. The researchers against the unrelated scientists, in free text and in the form. This shows whether the result of 17 Dec comes back when the answer is free text.

## What each outcome would lead to

| Outcome | What follows |
|---|---|
| A sample of 8 gives a higher answer than a sample of 2, beyond chance | The form's sample answer goes for every question that asks for a number. The prime run of 19 Dec is marked as measured with a form that moved the answer. |
| No gap between the samples, and the form with no sample matches free text | The form stays. The shrinking of the prime result has another cause, still to find. |
| The form with no sample differs from free text | The form itself moves the answer. Trials that measure a model's judgment go back to free text read by a script. |
| The researchers sentence works in free text and not in the form | The result of 17 Dec stands for free text, and FINDINGS.md says which form it holds in. |

## Limits

In [trial.yaml](trial.yaml), written before the run.
