The machinery this trial used was removed in the December 2026 cleanup; it is readable at https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/properties and https://github.com/usurobor/placebo/tree/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/skills.

# Trial: the property framework

Version 1 of the plan, 14 December 2026. Not yet run.

## The question

This project writes skills as lists of checkable properties and keeps shared properties in a library, on the belief that reusing a proven property is easier and safer than inventing one, as with code libraries. That belief is a skill claim. This trial tests it.

Two questions:

1. Does guidance built on the property framework produce better skills than no guidance, a placebo, or guidance a model writes for itself?
2. Does a rewrite of the framework from its goal, borrowing from existing frameworks, beat the first version we have now?

## The task

A writer agent receives one source text of prose rules and produces a skill for an agent that will check documents against those rules.

The guidance the writer holds is what varies. All guidance is given as rendered text of similar length where the arm allows.

## Arms

| Arm | What the writer holds |
|---|---|
| None | The task alone |
| Placebo | Version 1 with its working parts removed. Keeps: length, tone, headings, the words "property" and "check". Removes: the four parts of a property, the script-or-reader split, the library and the rule for using it, all examples |
| Self-written | Guidance for writing skills that the model writes for itself in one call, shown the goal and nothing of ours |
| Version 1 | The framework as of commit `4aebe23`: the schema, the format section of the registry, the properties runbook, and the library |
| Version 2 | A rewrite from the goal (below), by an agent that has version 1, may study existing frameworks under the build-or-borrow test, and has never seen the trial's sources, seeded faults or scorer |

The goal given to the authors of the self-written arm and of version 2: "Guidance that makes skills easier to write and more useful to the agent that follows them, by composing existing checkable properties where one fits."

Frameworks the author of version 2 should open first, each put through the adoption gates: the maintainer's own skill schema and methodology language in `usurobor/tsc`; the published Agent Skills format; assertion sets in evaluation tools that mix scripted and model-graded checks; behaviour-driven specifications with examples; design by contract. This list is from the planner's general knowledge and is unverified.

## Sources

Eight prose rule sets from outside this project, each 300 to 800 words, on different kinds of work: two on writing, two on code review, two on data reporting, two on process. Two of the eight contain a rule that an existing library property already covers, to give reuse a chance to show. The sources are chosen and frozen before version 2 is written.

## Outcomes

**Main outcome, the same for every arm.** For each source, three test documents carry seeded violations of its rules, and one carries none. A fresh checker agent holding only the produced skill lists the violations it finds. Scored by script against the seeding key:

- recall: seeded violations found;
- false alarms: findings that match no seeded violation, counted on all four documents;
- cost: tokens used by the writer, and by the checker.

**Secondary, framework arms only.** Schema validity; the share of reuse opportunities taken; the share of checks that are scripts and run without error on the test documents. These are reported apart, because only versions 1 and 2 can score on them.

## Design

- Every source meets every arm, with 3 repeats: 8 × 5 × 3 = 120 writer runs, each followed by 4 checker runs.
- The unit of analysis is the source. Repeats are averaged within a source and arms are compared across sources.
- One model in every seat, named in the report with its version.
- The seeding key is written by an agent that sees the source rules and none of the arms' guidance.
- Budget: about 12M tokens for the full design. A pilot on 3 sources with 2 repeats (30 writer runs, about 2.5M tokens) runs first, to measure the spread and to find faults in the plan.

## What this design cannot show

- Eight sources detect only a large effect. The report states the smallest effect the design could have found.
- Seeded violations cover the kinds of fault the seeder thought of.
- The test measures a skill used as a checker. A skill used to produce work is a separate trial.
- One model family. A result may differ on another.
- "Easier to write" is measured as writer cost in tokens. A person's effort is outside it.

## Review

As in [the trial rules](../README.md#review-of-every-trial): a fresh reviewer after each run, a new plan version and new predictions for any change, new sources for each version, a stop at reviewer satisfaction, three versions or the budget.
