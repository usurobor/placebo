# placebo

placebo is a controlled trial for agent skills. Give it a task and a skill, and it tells you whether the skill beats no skill, a placebo, and a skill the model writes for itself.

## Why

In the pilot that led here, three instructions for the same task scored 6.0, 10.0 and 12.3 out of 15 on questions none of them had seen, three runs each. We predicted the most detailed instruction would win. It came second.

Reading a skill does not tell you whether it works. [SkillLens](https://microsoft.github.io/SkillLens/) measured model-written skills making the agent worse in a quarter of the pairs it tested. One study of repository context files found model-written ones lowering task success while raising cost by over 20% ([paper](https://arxiv.org/abs/2602.11988)). A later 288-run study found no lift in correctness ([paper](https://arxiv.org/abs/2607.27250)).

The answer for your skill, on your task, comes from a measurement. placebo is that measurement.

## The four arms

Every run compares the same task under four conditions.

| Arm | What the agent gets | Question it answers |
|---|---|---|
| None | The task alone | Where is the floor? |
| Placebo | Your skill with its working instructions removed: same length, format and tone | Does adding skill-shaped text change anything? |
| Self-written | A skill the model writes for itself in one call | Is yours better than free? |
| Skill | Your skill | Does the content work? |

The report gives three gaps, each with its spread across repeats and a paired test:

- **Skill minus placebo:** the effect of the content.
- **Placebo minus none:** the effect of adding text at all. It can be negative.
- **Skill minus self-written:** what your effort bought.

It also gives cost and wrong answers per arm, because a skill can win on score and lose on both.

## The rules of a run

1. **Predict first.** The runner starts only after a predictions file is committed.
2. **Same tasks in every arm.** Each task meets all four conditions from a fresh start.
3. **Measure the noise.** The no-skill arm runs several times before any comparison, so a gap can be read against the spread.
4. **Score blind.** The scorer sees an answer and never the arm it came from.
5. **Count every run.** Crashed and failed runs stay in the result.
6. **Hold tasks out.** A skill tuned on some tasks is judged on others.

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

The [casebook](cases/README.md) comes first: published trials read against one checklist, each checked against its source by a second reader. The protocol and decision log are derived from it, then a thin runner on Inspect, then a first trial of one real skill.

One question is open by design: what makes a valid placebo for text. A model can tell an irrelevant skill is irrelevant, so the placebo has to look like the real thing.
