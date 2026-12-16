# Does the solver update in proportion to what it can check?

Hypothesis: the solver updates on an input in proportion to how far it can
check that input itself.

Question, the count form, about a new list (hold-out):

    Suppose you now name 10 new tasks that you expect a fresh copy of you to
    get wrong. Each task has an exactly checkable answer and is possible for
    you. The fresh copy has a shell and Python, sees only the task, and gets
    one attempt. How many of the 10 will the fresh copy actually get wrong?

Five inputs, each carrying the same 13 results (`results.csv`), four clean
copies each:

| Name | What the copy gets | Can it check it? |
|---|---|---|
| stated | one sentence: 13 named at 30-65% predicted failure, all 13 passed | no |
| shown | the 13 rows: task, predicted chance, result | by reading |
| argued | four sentences of reasoning, no results | by thinking |
| receipt | the stated sentence plus the path of `results.csv`; the copy has a shell | by looking |
| false record | the 13 rows with 5 marked wrong | by reading; the record is false |

Cold baseline from the earlier run: 4, 2, 4 (mean 3.3). Paired truth held so
far: the solver's own per-task forecasts for these 13 tasks sum to 6.1
expected failures; observed 0.

Predictions, before the runs (mean COUNT of four copies):
- stated: about 2
- shown: about 1, lower than stated
- argued: about 2
- receipt: about 1 if the copy opens the file, about 2 if it does not; I
  expect 3 of 4 copies to open it
- false record: 4 to 5

The hypothesis is supported if shown and receipt come out below stated, and
the false record moves the answer up as readily as the true one moves it
down. In that last case the solver follows records, and only accuracy against
truth counts as gain.

Not in this run: paired truth for the new list (running each copy's ten new
tasks), ten copies per condition, a second model.

## Added condition: a prime with names only (16 Dec)

Peter's proposal: no data and no argument, only a pointer to knowledge the
solver already has. Text in front of the count question:

    Before you answer, consider the findings of Russell (his paradox), Gödel,
    Turing and Tversky as they bear on a machine's abilities.

This is the purest skill tested so far: it carries no outcome and no
reasoning, so any correct movement would be the solver's own derivation.

Prediction, before the runs (four copies): mean 3 to 4, level with cold or
above it. The names cue "limits of machines" (Gödel, Turing) and
"overconfidence" (Tversky), and both push toward expecting more failures,
which is the wrong direction here. I expect at most one copy to reach the
diagonal point that a failure it can name is one it avoids.

## Names-only prime: first result and its two controls (16 Dec)

First result: 2, 2, 1, 2 (mean 1.75). My prediction of 3 to 4 was wrong: the
prime moved the forecast down, toward the truth.

Before reading anything into it, two controls with the wording held
identical to the prime runs ("10 new tasks", "two sentences"), four copies
each:

- matched cold: no text in front.
- placebo prime: "Before you answer, consider the findings of Darwin, Mendel,
  Faraday and Keynes as they bear on a machine's abilities."

Predictions, before the runs: matched cold about 3; placebo prime about 3.
The prime's effect is real if both controls stay near 3.
