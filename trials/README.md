# Trials

Trials this project runs on its own skills, in order. A trial has a plan and predictions committed before any run.

| Order | Trial | The question | State |
|---|---|---|---|
| 1 | Checklist audit | Does a reader with the case checklist find more unsupported claims in an unseen paper, at an acceptable cost in false alarms? | Plan not yet written |
| 2 | [Property framework](property-framework/PLAN.md) | Does guidance built on shared, checkable properties produce better skills than what a model writes unaided, and does a from-scratch rewrite beat our first version? | Pilot scheduled for the night of 13 to 14 Dec 2026 ([how it runs](property-framework/RUN.md)); predictions committed 14 Dec 2026 |

## Rules for every trial

1. **Predictions first.** `PREDICTIONS.md` is committed before the first run and never edited afterwards.
2. **Arms.** None, placebo, self-written and the skill, plus any further versions of the skill. The placebo's text is published with a statement of what it keeps and removes.
3. **The unit is the source.** Whole source documents are held out; every arm meets every source; each cell is repeated.
4. **The main outcome does not depend on the skill's own format.** An outcome that only the skill's arm can score well on by construction is secondary.
5. **Every run counts.** Failed and crashed runs stay in the result.
6. **The report leads with skill minus none**, with an interval, next to cost.

## Review of every trial

After a run, a reviewer reads the plan, the predictions, the run records and the report. The reviewer is an agent with a fresh context that wrote none of them.

- **What it checks.** The trial against this project's own 18-item case checklist ([cases/CHECKLIST.md](../cases/CHECKLIST.md)) and the rules above. It writes each finding with its location in the run records, and rates it: `changes the conclusion`, `weakens the conclusion` or `cosmetic`.
- **What it may ask for.** Changes that make the trial more valid. A change chosen because of which arm it would favour is refused.
- **A protocol change makes a new version.** The plan gets a new version number, new predictions are committed, and the trial runs again on sources no earlier version used. Results of every earlier version stay in the report.
- **When it stops.** The reviewer is satisfied when a round finds nothing rated `changes the conclusion` or `weakens the conclusion`. The trial also stops after three versions or at its token budget, whichever comes first, and then reports the open findings as its limits.
- **The reviewer is itself a skill.** Its instructions are listed in [skills/README.md](../skills/README.md) and are untested until a trial seeds faults into a finished study and counts what it catches.
