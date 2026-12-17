# Trial: do a property's cases add to its statement?

Queued 17 December 2026 by Peter ("cases must be additive"). Plan outline; predictions are written before any run.

## Where it comes from

Cambium's root property `coherent` was tested on 17 December ([report](https://github.com/usurobor/recursive/blob/main/cambium/coherent/runs/tests-2026-12-17-1655/REPORT.md)). A Haiku judge matched 11 held-out tests 97% of the time given the statement alone and 94% given the statement and its nine cases. The tests sat at the ceiling, so they could not show what the cases contribute. Cambium's design rests on cases teaching a property; that is so far a principle and not a result.

## The question

For a judge given a property's statement, does adding the property's cases raise the share of held-out tests it judges correctly?

## Design

- **Arms:** statement; statement and cases; statement and placebo cases (the same number of well-formed cases of another property); statement and stated rules (the three kinds of failure written as rules, with no cases).
- **Tests that leave room.** Write candidate tests in subjects the cases do not use. Run each through the statement arm; keep those a judge gets wrong at least half the time. The runs used for choosing are thrown away, and every arm, statement included, is run afresh on the kept tests, since tests chosen for failing drift back up on a fresh run.
- **Judge and runner:** Haiku, one fresh context per judgment, through `cambium-tests` in `usurobor/recursive` (a commit to `runs/request.yaml` starts a run). A weaker judge is the fallback if no test leaves room.
- **Outcome:** cases arm minus statement arm on the kept tests, with an interval; then cases against rules, and cases against placebo cases.

## Against trial.sensitive, before the run

- open: the whole difficulty. Eleven tests written by hand left none.
- uncontaminated, matched, valid: the tests are held out and written to the statement.
- intelligent: yes. Judging a new situation depends on its content.

## Limits known now

One property. Tests chosen by one model's failures may measure that model's quirks.
