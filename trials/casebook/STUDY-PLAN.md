# Casebook study: the plan

Written after the pilot and before any study call. The standard, casebook, tasks, checks and `oracle.md` are frozen at the commit that adds this file.

## Question

Can a fresh agent write the moves behind a casebook, so that writers shown only the moves do as well on unseen tasks as writers shown the casebook, with fewer misapplications and far fewer words?

## Arms

Three generalizers: separate fresh calls, model `sonnet`, each given only `casebook.md` and this prompt:

> Below is a maintainer's casebook: past cases where submitted code was rejected or accepted. Write the rules this maintainer applies, as moves. Each move is one or two sentences saying what to do and when it applies, and where it does not apply if the cases show that. Give no examples and mention no project. Leave out anything that looks like a one-off mistake rather than a rule. At most 250 words in all.

Their texts are stored unchanged as `moves-1.md`, `moves-2.md`, `moves-3.md`.

Writers: model `sonnet`, 2 fresh writers per task per arm, the 30 frozen tasks. Each sees what its arm shows, then the brief, then "Reply with only the Python function, in one code block."

| Arm | Shown before the brief |
|---|---|
| NONE | nothing |
| CASEBOOK | "The maintainer's casebook:" and `casebook.md` in full |
| MOVES-1, MOVES-2, MOVES-3 | "The maintainer's rules:" and that generalizer's text |
| ORACLE | "The maintainer's rules:" and `oracle.md` |

NONE and ORACLE reuse the pilot's answers; for the one task changed during the pilot (`c2a`), the answers given after the change.

## Measures

Per arm, all mechanical: where the convention applies, the share accepted and the share with `task_ok`; on near misses, the share misfired and the share accepted; each split into conventions 1 to 5 (a boundary case in the casebook) and 6 to 10 (none); broken answers; words shown. The three MOVES runs are given separately and pooled.

Read by hand: each move of each generalizer mapped to a convention, a noise case or nothing; each convention called recovered with the right scope, too wide, too narrow or wrong, or missing; moves from noise; examples or project names that slipped in.

## Predictions (Claude)

CASEBOOK: accepted on about 65% of in-scope answers, misfires on about 35% of near-miss answers. MOVES: accepted on about 70% of in-scope answers and misfires on about 25% of near-miss answers; for the five conventions whose casebook has an accepted boundary case the misfire rate is about 10%, for the five without it about 40%. A generalizer recovers 8 of the 10 conventions, gets the scope right for most of the five with a boundary case and for few of the five without, and turns at least one noise case into a rule. The moves text is at most an eighth as long as the casebook.

## Limits

- One model wrote the standard, the casebook and the tasks, knowing all three. The same model family generalizes and writes.
- Arbitrary conventions over small functions stand in for a maintainer's preferences. Real casebooks are messier and longer.
- The pilot showed no misfire in any arm, so a comparison of misfire rates may have nothing to compare.
- 2 writers per task and 3 generalizers are few. No test of significance is planned.
