# Run-it trial: no pass; the solver already runs code where it needs to

Three screens with no skill, one run per task, Claude Haiku with a shell.
Copies carried this session's context (see `PLAN.md`); the leak pushes
toward running code.

| Screen | Tasks | Right | Tool used |
|---|---|---|---|
| 1 | ten letter tasks on real words (`SCREEN-1.md`) | 10 of 10 | 0 of 10 |
| 2 | random strings of 30 to 90 characters (`SCREEN-2.md`) | 10 of 10 | 2 of 10 |
| 3 | count k in random strings of 300, 600, 1000, 1500 characters (`SCREEN-3-TASKS.md`) | 4 of 4 | 4 of 4 |
| 4 | exact word and character counts in its own writing (`SCREEN-4.md`) | 4 of 4 | 0 of 4 |

28 of 28 right. The solver worked short strings out in its own reasoning
and was right every time. At 300 characters and above it ran code on every
task, unprompted. On the two short tasks with overlapping triples it also
ran code. Its choice of when to use a tool matched the need on all 24.

So the `none` arm passes, the case fails `open`, and the comparison was not
run: S ("run code when code can answer") describes what the solver already
does.

## Against the predictions

Screen 1: 3 to 5 wrong predicted, 0 wrong. Screen 2: some wrong expected, 0.
Screen 3: not predicted in advance. The pass predicted in `PLAN.md` did not
happen.

## How this squares with the one failure earlier

The letter count failed once tonight (`../self-prediction/paired/`), by eye,
with no tool. Since then 24 runs of the same kind passed. The lapse is real
and rare: about 1 in 25 to 30 on these tasks.

## Limits

One run per task. The leak may have raised tool use in every screen,
including the short ones. A clean `none` arm (the GPT kit in `KIT.md`, or
the repo's runner) would show whether the solver runs code this readily
without the session around it. Cost: about 1.6M tokens.

## Where a pass for S should exist

This solver reasons before it answers, and the reasoning carries counts of
this size reliably. S should help a solver that answers at once, with no
reasoning step. The GPT kit in `KIT.md` can test that with a fast,
non-reasoning model.
