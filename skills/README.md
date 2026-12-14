# Skills this system uses

Every instruction text a model follows here is a skill, and every skill makes a claim: with this text, the work comes out better than without it. This file lists them, so the system can test its own skills with its own method.

A skill is tested when it has a task, a scorer and four arms (none, placebo, self-written, skill), with predictions committed first. Until then its claim is an assumption.

| Skill | Text | Used by | The claim | How it could be scored | Tested |
|---|---|---|---|---|---|
| Case checklist | [cases/CHECKLIST.md](../cases/CHECKLIST.md) | harvest, the independent check | A reader with the checklist finds more unsupported claims in a paper, at an acceptable cost in false alarms | Blind grading of findings against an answer key on unseen papers; seeded errors caught | No. First trial planned |
| Case writing | [case-writing.md](case-writing.md) | harvest, when it writes a case | A case written with it has fewer errors of substance and is faster to check | Errors found per case by the independent check; minutes to verify ten random lines | No |
| Harvest runbook | [ops/HARVEST.md](../ops/HARVEST.md) | harvest loop | A run following it produces a case that survives the independent check with fewer errors of substance | Errors of substance per case found by the checker and by the daily spot check | No |
| Daily review runbook | [ops/REVIEW-DAILY.md](../ops/REVIEW-DAILY.md) | daily review loop | The review catches real problems in the day's commits | Seeded faults in a copy of the repository: caught or missed | No |
| Weekly review runbook | [ops/REVIEW-WEEKLY.md](../ops/REVIEW-WEEKLY.md) | weekly review loop | The review's recommendations improve yield or cut cost the following week | Before and after: cost per accepted case, steps moved to scripts | No |
| Design check | [ops/DESIGN-CHECK.md](../ops/DESIGN-CHECK.md) | anyone writing or changing a loop | A loop designed with it uses a model in fewer steps | Count of model steps in designs for the same task, judged for correctness | No |
| `write` | the maintainer's writing skill, kept outside this repository | all prose written here | Text written with it is understood on the first read | Readers answer questions from the text; fewer errors, less time | No |

## Format

A skill is a short list of properties of the finished work. Each property has four parts:

- **the property**, as one positive statement in its heading;
- **why**: what goes wrong without it;
- **verify**: how to check it, by script where a script can;
- **one miss and its fix**, small and taken from real work where possible.

[case-writing.md](case-writing.md) is the first skill in this format. A runbook is a different thing: it gives the order of steps, and points to skills for what good output looks like.

## Rules

1. **A new instruction text gets a row here** in the commit that adds it.
2. **Retest on change.** A skill whose text changes loses its "tested" mark until the trial is run again. Test on change, as code is tested; a calendar alone would retest what has not moved.
3. **Order by exposure.** Test first the skill that runs most often and costs most when wrong.
4. **The scorer stays outside the skill.** A skill is never graded by a reader who holds that skill, and predictions are committed before the run.
5. **A skill that loses to none or to self-written is removed or rewritten.** That result is recorded as a case built from this project's own trial.
