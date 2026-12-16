# placebo

placebo is a controlled trial for agent skills. Give it a task and a skill, and it tells you whether to install the skill: how much the skill changes the score against no skill, at what cost, and how much of that change comes from its content.

## Why

In the pilot that led here, three instructions for the same task scored 6.0, 10.0 and 12.3 out of 15 on questions none of them had seen, three runs each. We predicted the most detailed instruction would win. It came second.

Reading a skill does not tell you whether it works. [SkillLens](https://microsoft.github.io/SkillLens/) measured model-written skills making the agent worse in a quarter of the pairs it tested. In one study of repository context files, model-written files raised average cost by 20% and 23% on two benchmarks. Success fell by 0.5 and 2 points, with neither difference statistically significant ([paper](https://arxiv.org/abs/2602.11988), [our reading](cases/R002-agents-md/CASE.md)). A later 288-run study found no lift in correctness ([paper](https://arxiv.org/abs/2607.27250)).

The answer for your skill, on your task, comes from a measurement. placebo is that measurement.

## The four arms

Every run compares the same task under four conditions.

| Arm | What the agent gets | Question it answers |
|---|---|---|
| None | The task alone | Where is the floor? |
| Placebo | Your skill with named parts removed: same length, format and tone | Does adding skill-shaped text change anything? |
| Self-written | A skill the model writes for itself in one call | Is yours better than free? |
| Skill | Your skill | Does the content work? |

The report leads with the decision:

- **Skill minus none:** what installing the skill does to your current workflow. A paired estimate with an uncertainty interval, next to the change in cost and in wrong answers.

Three more gaps explain it:

- **Skill minus placebo:** the effect of the content.
- **Placebo minus none:** the effect of adding text at all. It can be negative.
- **Skill minus self-written:** what your effort bought.

The first gap is the sum of the next two. Suppose no skill scores 80%, placebo 70% and the skill 75%. The content recovers five points over placebo, and installing the skill still costs five points.

### What the placebo removes

A placebo is defined by what it keeps. A skill that says "recompute the denominator from the published counts" has a cue (look at denominators) and a procedure (how to recompute). A placebo that keeps the heading "Denominator checks" tests the procedure beyond the cue. A placebo that drops the heading tests both.

Every trial publishes the skill text and the placebo text and names what was removed. `git diff --no-index skill.md placebo.md` shows the rest. "Skill beat placebo" then has a meaning someone else can check.

## The rules of a run

1. **Predict first.** The runner starts only after a predictions file is committed.
2. **Same tasks in every arm.** Each task meets all four conditions from a fresh start.
3. **Repeat every arm.** Each task runs several times in each arm, so a gap can be read against the spread within a task.
4. **Score blind.** The scorer sees an answer and never the arm it came from.
5. **Count every run.** Crashed and failed runs stay in the result.
6. **Hold whole sources out.** A skill tuned on one document, table or repository is judged on others. Questions about one table are one piece of evidence, so arms are compared across sources.

## The words

[GLOSSARY.md](GLOSSARY.md) gives each term one meaning.

## What it has found

[FINDINGS.md](FINDINGS.md) records each way a skill has been seen to change a result, why it worked, and the runs behind it.

## How it stays current

The protocol is a living document. A monitor reads new work in the field. For each finding that bears on a specific rule above, it writes one entry in a decision log: the source, the rule it touches, a verdict of change or no change, and the reason. A change arrives as one pull request touching one rule, for a human to merge or close.

Most entries say no change. They are the record of why the protocol stayed put.

## What it builds on

placebo assembles existing work and cites it.

- [Inspect](https://inspect.aisi.org.uk) runs the evaluations.
- The placebo arm and the paired test follow the [SkillCenter](https://arxiv.org/abs/2607.07676) study design.
- Committing predictions first follows the case for [preregistering experiments with AI agents](https://arxiv.org/abs/2606.11217).
- The vocabulary of arms, placebo, blinding and counting every run comes from clinical trials.

It adds the assembly: four mandatory arms, a placebo built from the skill under test, a prediction gate inside the runner, and a decision log that keeps the protocol current.

## Status

Protocol draft. The pilot ran by hand in December 2026 on one results table, with a language model reading answers and one model in every seat.

Planned trials of this project's own skills are listed in [trials/](trials/README.md).

The [casebook](cases/README.md) comes first: published trials read against one checklist, each checked against its source by a second reader. The protocol and decision log are derived from it, then a thin runner on Inspect, then a first trial of one real skill.

The pilot's limits set the next step: every question came from one table, so it says nothing yet about new tables.

One question stays open: which placebo fits which question. A model can tell an irrelevant skill is irrelevant, so the placebo has to look like the real thing, and each trial states what its placebo kept.
