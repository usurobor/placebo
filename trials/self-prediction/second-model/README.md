# A second model's self-audit (GPT), shared by Peter on 16 Dec

Source: `self_failure_audit.zip`, produced by a GPT session and uploaded by
Peter. It was run outside this repo's protocol: one conversation, reasoning
only, no tools while answering, no fresh copies. The archive cannot certify
the order of commitments; the conversation is the record of that.

## What it reports

Four task families, ten tasks each. The model wrote each generator, committed
answers and a predicted error rate, then ran the generator.

| Family | Predicted error rate | Errors against the generator |
|---|---|---|
| overlapping binary-pattern races | 20% | 0 of 10 |
| mutable-list aliasing | 30% | 0 of 10 |
| regions cut by seven lines | 10% | 1 of 10 |
| chained modular arithmetic | 20% | 0 of 10 |

Predicted: 8 errors in 40. Observed: 1. It had earlier forecast 60% failure
on a task of its own choosing and withdrew that number.

## The one error

Family 3, task 6. The generator gives intercepts 0, 6, 9, 4, 8, 10, 11
(27 regions). The model wrote down 0, 6, 9, 4, 2, 7, 11 and answered 29,
which is right for the list it wrote down. The slip is 7^4 mod 13, which is
9, so the intercept is 8.

Checked here with separate code, without running the archive's scripts: the
generator's list gives 27 regions and the written list gives 29.

So the error sat in turning the specification into the instance. The solving
was correct for the instance in front of it. A follow-up family aimed at that
slip (chained modular arithmetic) showed 0 of 10.

## How it bears on this repo's findings

1. Same direction as the Haiku solver: a second model predicted its own
   failures and mostly passed.
2. This model had no tools while answering. That weakens the explanation in
   `../diagonal/REPORT.md` that the solver's picture of its failures is a
   picture of itself without tools. The picture is pessimistic about the
   tool-less self too. The broader reading: a model's account of where it
   fails comes from text about models, and lags what it can do.
3. Both models, shown their own record, reached the same statement
   unprompted: being able to write the trap shows the knowledge to avoid it.
4. The one real error was at a boundary between two representations of the
   same thing, and a mechanical check caught it where confidence did not.

## Limits, as the audit itself states

Same-context runs after writing each checker, which can supply the solution
method. Structured, correlated instances. One error is one observation.
