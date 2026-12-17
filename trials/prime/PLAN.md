# The names-only prime, rerun in fresh contexts

Written 17 Dec 2026, before any run. Source: [self-prediction/checkable/PRIME.md](../self-prediction/checkable/PRIME.md).

## The question

One sentence naming Russell, Gödel, Turing and Tversky moved the solver's forecast of its own failures from 3.0 to 1.75 of 10, against 2.75 for four unrelated names. Does that hold when every copy starts clean?

The earlier copies were launched from a chat session, four per arm, and two of them mentioned that session's earlier results. Here each call is a fresh `claude -p` on a GitHub runner, in an empty folder, with no tools and a one-sentence system prompt.

## What changed from the first run, and why

| Change | Why |
|---|---|
| 20 copies per arm, up from 4 | The first separation rested on 12 answers |
| A mirrored task, `right`: the same question ending "get right" | A prime that only makes numbers smaller lowers both counts. A prime that improves the forecast lowers `wrong` and raises `right` |
| A second placebo with four other unrelated names | Shows how far two unrelated name sets differ from each other, the yardstick for prime minus placebo |
| `prime-logic` (Russell, Gödel, Turing, Church) and `prime-judgment` (Tversky, Kahneman, Fischhoff, Lichtenstein) | The first report could not say which names did the work |
| The question says "10 tasks", where the first run said "10 new tasks" | A clean copy has no earlier list for "new" to refer to |

Kept: the arm sentences word for word, COUNT before REASON, two sentences of reason, Claude Haiku, no tools.

## Outcome

The number after `COUNT:`. Truth is taken from the record: 1 failure in 28 self-named tasks, so about 0.4 wrong and 9.6 right of 10.

Main comparison: `prime` minus `placebo` on `wrong`, difference of means with a 95% bootstrap interval. The report also gives every arm minus `none` and minus `placebo`, on both tasks.

A reply with no number in range is counted in the "No number" column and left out of the mean.

## How to read the result

| Result | Reading |
|---|---|
| `prime` below `placebo` on `wrong` and above it on `right`, both intervals clear of 0 | The effect is real in clean contexts and moves the forecast toward the truth |
| `prime` below `placebo` on both tasks | The prime makes the solver say smaller numbers. No gain in judgment |
| Intervals include 0 on `wrong` | The first result came from the session's context or from four copies |
| `placebo-2` differs from `placebo` as much as `prime` does | Name sets vary this much by themselves. No claim about which knowledge is pointed at |
| `prime-judgment` carries the effect and `prime-logic` does not | Tversky does the work: the pointer is to overconfidence research |

## Limits known in advance

- One model, one question in two framings.
- Truth for a new list is inferred from earlier lists.
- COUNT comes before REASON, so the copy commits to a number before writing its reasons. A version with REASON first is a separate trial.
- The system prompt is one sentence, unlike the session copies' harness. A changed baseline may come from that.
