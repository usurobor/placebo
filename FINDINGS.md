# When a skill changes the result

This file records each way a skill has been seen to change a task's result, why it worked, and the runs that show it.

A **solver** is whatever performs the task: a model together with the tools and instructions it runs with.

## The clearest case so far

A model was asked to fill a spreadsheet with lookups and statistics. It wrote correct formulas ten times out of ten and failed ten times out of ten: the saved file held formulas without their calculated values, and the scorer read every cell as empty. Most runs said so in their own report and delivered the file anyway.

With a general spreadsheet skill in the folder, four runs of five passed. The skill says a file written this way needs recalculating, calls the step mandatory, and ships a script that does it. Two unrelated skills of the same length changed nothing.

The solver already knew the fact. The skill changed what it did.

## Ways a skill has changed a result

| # | What the skill does | Why it works | Seen in | Strength |
|---|---|---|---|---|
| 1 | Makes the solver do a step it knows about and skips | The solver treats the step as optional. The skill calls it mandatory and hands over the tool | [protein-expression-analysis](trials/skillsbench-protein-expression-analysis/REPORT.md): 4 of 5 with the skill, 0 of 10 without | One task. Skill against none, p = 0.048 |
| 2 | Settles a doubt about what a tool can do | Without it, six runs of ten said the library cannot build pivot tables and wrote formula tables. With it, every run built them | [sales-pivot-analysis](trials/skillsbench-sales-pivot-analysis/REPORT.md): real pivot tables in 5 of 5 against 4 of 10 | One task. The behaviour separates (p = 0.04); the score does not (p = 0.33) |
| 3 | States a rule that only the task's author knows, and the scorer checks that rule | The task text leaves the rule out, so no solver can find it | The stale-instruction study, by its own numbers: 4.2% to 91.4% from one sentence ([assessment](assessments/trials/stale-docs-data.yaml)). `llm-prefix-cache-replay`, on reading: the skill gives the queue-sizing rule the scorer's reference code uses | Large and circular. It measures whether an instruction is obeyed |

## What counts as a skill worth testing

A skill can change a result by getting a rule obeyed, by getting a mechanical step done, or by improving a judgment. This project measures the third.

| What the skill adds | Example | Where it belongs |
|---|---|---|
| A step done the same way whatever the task | recalculate before saving | code |
| A rule that takes judgment to apply | match the existing code's conventions | a stated property with a checker |
| Help with a judgment no rule settles | which reading of an ambiguous task is right | a skill, and a trial of it |

By this cut, row 1 is a step for the pipeline, row 2 is a capability for a tool, and row 3 is a rule for the task text. Each row names a remedy. None of them is yet a case of a skill improving a judgment, and finding one is the open goal.

Two parts of `trial.sensitive` carry the cut: `intelligent` (applying what the skill adds depends on the content of the task) and `valid` (the scorer fails only outputs that do not do the task as stated).

## When a skill has nothing to show

| What happens | Seen in |
|---|---|
| The solver already succeeds without it | [3d-scan-calc](trials/skillsbench-3d-scan-calc/REPORT.md), 5 of 5. One no-skill run each also passed `r2r-mpc-control`, `tictoc-unnecessary-abort-detection` and `offer-letter-generator`. The Popperian-skill study reports 95.1% with no skill ([audit](cases/MATERIAL.md), read from the paper) |
| Something the skill does not touch decides the run | `sales-pivot-analysis`: 14 runs of 15 fail one test about a state value, in every arm |
| The scorer is wrong | [xlsx-recover-data](trials/own-case-relation-testing/REPORT.md): the test expects a five-year mean in a row where every known cell is a six-year mean; 5 no-skill runs of 5 wrote the right value and failed |

## What a no-skill failure means

A task the solver fails without a skill is a candidate and nothing more. Of the five tasks where no-skill failed, the cause was an unstated rule in one, a mechanical step in one, a wrong scorer in one, and is unread in two. When every run fails the same test with the same value, read the scorer before writing a skill.

## What four built cases showed

A [loop](trials/own-cases/README.md) built four cases with generators, each aimed at a different kind of judgment: resisting a familiar answer, finding an unstated rule, choosing a search, and reading a dense policy. No-skill scored 100% in three of them and 75% in the fourth.

- **The solver's default method is the one a skill would teach.** It enumerates, bounds and checks without being told.
- **Its one failure was stopping too early, and one line of scorer feedback fixed it.** This is the first direct support here for the idea that a verifier's feedback can do the work of a skill.

## What the solver's own predictions showed

Asked to name tasks a fresh copy of itself would get wrong, the solver named
nine over three rounds, at 35-55% stated chance of failure. A clean copy got
all nine right. See `trials/self-prediction/`.

- The solver underrates itself, as I did when I wrote cases for it.
- A failure it can state as a short task is one a copy avoids, because writing
  the trap takes the knowledge that avoids it.
- The failures seen so far were lapses inside long tasks, with the knowledge
  present. One line of scorer feedback fixed the one we tested.
- Told how it fails, the solver rebuilt both failure kinds as fair tasks with
  every requirement stated. Clean copies passed them 4 times of 4. The earlier
  failures had the deciding requirement unstated or unknowable. See
  `trials/self-prediction/search/REPORT.md`.
- Asked cold whether it could find a task it fails within nine tries, the
  solver said yes at 85%. It had found none. Shown that record, it dropped to
  20% and named the cause: a trap it can name is one it already handles. Its
  picture of its own failures describes itself without tools. See
  `trials/self-prediction/diagonal/REPORT.md`.
- Asked how many of 10 self-chosen tasks a fresh copy would get wrong, cold
  copies say 3.3 on average; observed is 0 of 13. One-sentence texts move the
  answer by at most 1.3, including a sentence that states the outcome. The
  full record of tasks and results moved an earlier wording from 85% to 20%.
  See `trials/self-prediction/count/REPORT.md`.
- With the information held equal, a one-sentence statement of the totals
  moved the forecast as far as the 13 rows did (1.25 and 1.0). A false record
  was followed exactly (4.0). Given a file with the results and a shell, no
  copy opened it. The solver takes specific numbers at face value, stated or
  shown, true or false. See `trials/self-prediction/checkable/REPORT.md`.
- A prime that only names Russell, Gödel, Turing and Tversky lowered the
  forecast from 3.0 to 1.75; naming four unrelated scientists gave 2.75. It
  carries no outcome and no argument, and the copies supplied the reasoning.
  This is the first input here that improved an answer without handing over
  the answer, a fact, or a step. Four copies per condition. See
  `trials/self-prediction/checkable/PRIME.md`.
- In the paired form, where each copy names tasks with a chance for each and
  every task is run, 1 of 15 failed against 4.9 expected. The failure was a
  letter count done by eye, forecast at 15%, the lowest of the fifteen. It is
  the first named task a fresh copy has failed (1 of 28). The names-only
  prime did not lower per-task chances here. See
  `trials/self-prediction/paired/REPORT.md`.
- Asked to name a task a fresh copy always fails cold and passes with a
  prompt, nine copies named none that qualifies. Five said they could not;
  four offered a task that hides a fact and called it trivial. None built a
  task from its own reply. In a task where a copy wins by differing from its
  cold self, copies given a note mostly ignored the difference. See
  `trials/self-prediction/always-fail/REPORT.md`.

## What the placebo arm has shown

Unrelated skills of the same total length have not helped. In the protein trial the placebo arm scored 0 of 5, the same as no skill. In the sales trial it scored 4.2 tests lower than no skill, within noise.

## What a skill costs

The skill arm used 8% more tokens per run than no skill in the protein trial and 10% more in the sales trial.

## Open questions

1. **Text or tool?** The spreadsheet skill both says "recalculate" and ships the script. No trial has split the two.
2. **Does row 1 hold across tasks?** The same skill serves 13 tasks in SkillsBench. One has been tried.
3. **How often is a published gain of the row 3 kind?** Two of the six sources read closely are.
4. **Does a skill the model writes for itself do as well?** That arm has not been run.
5. **Does a stronger or weaker solver move a task between "nothing to show" and row 1?**
6. **Is there any task a script can score where this solver's judgment fails and a skill repairs it?** Four built cases and eleven benchmark tasks have not produced one.
7. **Does scorer feedback replace a skill in general?** It did in the one run where it was tried.

## Limits

Every run here used one solver, a Claude Haiku subagent, on tasks from one benchmark, five runs an arm, in a plain folder in place of the benchmark's own image. Each row rests on one task. The figures for the stale-instruction and Popperian studies are theirs and have not been recomputed here.

## Adding to this file

A trial's report adds its result to the row it supports or contradicts, or adds a row. A row keeps every result, including the ones against it.
