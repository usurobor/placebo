# Cases built to pass

A loop that tries to build a case passing all seven parts of `trial.sensitive`, run on 16 December 2026 at the maintainer's request.

**After four rounds no case passed. Every one failed the same part, `open`: the solver already succeeds without a skill.**

## The loop

1. Name an area and say why a case there should pass.
2. Build it with a generator that keeps the answers, so the scorer is right by construction.
3. Read first: an independent reader solves the tasks from the text alone and must match the generator.
4. Run no-skill on a practice set. Above 70%, stop and change the case.
5. Otherwise run the arms on a fresh set.
6. Record what was learned and choose the next change.

Each round's skill, placebo and predictions were committed before its first solver run.

## The rounds

| Round | Area | Kind of judgment | No-skill result | Independent reader |
|---|---|---|---|---|
| [1](puzzles/ROUND-1.md) | Famous probability puzzles with a detail changed | resisting a familiar answer | 36 of 36 | 24 of 24 |
| [2](induction/ROUND-2.md) | Finding an unstated rule on a grid | forming and testing hypotheses | 18 of 18 | 12 of 12 |
| [3](packing/ROUND-3.md) | Packing with a known minimum | choosing a search and knowing when to stop | 24 of 32 instances, 6 runs of 8 | not needed |
| [4](policy/ROUND-4.md) | Applying a ten-section written policy | reading boundaries and exceptions | 36 of 36 | 40 of 40 |

The solver in every round was a Claude Haiku subagent with file and shell tools.

## What the loop found

1. **The solver's default method is the method a skill would teach.** Unasked, it wrote out the stated process, enumerated candidates in code, computed a lower bound before packing, and listed boundary words before applying a policy. Each skill written for these rounds describes what the no-skill runs already did.
2. **Its one kind of failure was a wrong belief about when to stop.** In round 3, two runs of eight stopped at 13 bins and called it "likely optimal".
3. **One line of scorer feedback corrected that failure.** Told "13 bins, and the minimum is 12", the failed run found 12 on every instance.
4. **A harder version is not a way out.** At 20 bins the generator's own search did not finish in five minutes, so a larger task would not be known to be solvable.

## Why the loop stopped at four

A fifth round needs a kind of judgment the first four did not cover, that a script can score, and that this solver fails. Recognition, induction, search and reading are covered. The changes left are of a different sort: a weaker solver, a solver without code, or tasks scored by a judge. Each changes the question more than the case.

## Limits

One solver. Practice sets of 4 to 12 tasks and three runs each. The tasks were written by the author of the skills. Subagents carry some context from the session that starts them. The skill and placebo arms were never run, because no round got past the no-skill gate.
