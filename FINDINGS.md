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
| 3 | States a rule that only the task's author knows, and the scorer checks that rule | The task text leaves the rule out, so no solver can find it | The stale-instruction study, by its own numbers: 4.2% to 91.4% from one sentence ([assessment](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/assessments/trials/stale-docs-data.yaml)). `llm-prefix-cache-replay`, on reading: the skill gives the queue-sizing rule the scorer's reference code uses | Large and circular. It measures whether an instruction is obeyed |
| 4 | Points the solver at knowledge it already holds that bears on its own judgment | One sentence naming Tversky, Kahneman, Fischhoff and Lichtenstein, with no data and no argument. The solver applies the overconfidence findings to its own forecast | [prime](trials/prime/REPORT.md): forecast of own failures 2.45 of 10 against 5.53 with unrelated names (truth about 0.4); the mirrored question moves the right way too | One model, one abstract question, 20 fresh copies per arm. Difference -3.08, interval -3.91 to -2.19. It does not carry over to concrete tasks: shown a task, the solver forecasts 80 to 90% failure where the measured rate is 0 to 50%, and the same sentence changes nothing ([forecast-cells](trials/forecast-cells/REPORT.md)) |
| 5 | States the solver's own measured track record | A fact about itself that the solver does not hold. It forecasts from how a task looks and expects to fail; the record replaces that | [forecast-record](trials/forecast-record/REPORT.md): forecast of a wrong answer falls from 79 to 31 on tasks it never got wrong (truth 0), using a record from other kinds of task | One model, 24 task sizes, truth measured. The level is fixed; the solver still cannot tell which task is hard |
| 6 | Has the solver write down the thing it is forecasting about, before it forecasts | Asked about tasks it has not named, the solver answers from the question's premise. Once it has written the tasks it inspects them. No outside information is added | [own-tasks-reask](trials/own-tasks-reask/REPORT.md): forecast of own failures falls from 5.0 to 2.3 of 10 in the same conversation (observed 0.16 after the key audit; 0.4 as first published), in every arm; the later forecast tracks each copy's outcome (correlation 0.26, interval 0.09 to 0.43, against 0.11, after the [key audit](trials/own-tasks/key-audit/KEY-AUDIT.md); 0.56 as first published, raised by tasks whose key was a refusal) | One model. Works where the object of the forecast was missing. Does nothing where the task is already in view ([forecast-articulate](trials/forecast-articulate/REPORT.md)) |
| 7 | Has the solver name its likely error before it commits | It knows the error and its remedy: asked to name it, it names it exactly and switches from deriving the answer to counting it, the step that cannot make that error. The sentence names no method | [key-errors](trials/key-errors/REPORT.md): wrong answer keys on one counting problem 0 of 50 against 10 of 50 with nothing added (−0.20, interval −0.32 to −0.10); 0 of 30 against 5 of 30 with a placebo of the same form (−0.17, −0.3 to −0.0); programs that count 24 of 30 against 4 | One model, one problem. The first placebo named a module and caused the same switch; the second did not |

## What counts as a skill worth testing

A skill can change a result by getting a rule obeyed, by getting a mechanical step done, or by improving a judgment. This project measures the third.

| What the skill adds | Example | Where it belongs |
|---|---|---|
| A step done the same way whatever the task | recalculate before saving | code |
| A rule that takes judgment to apply | match the existing code's conventions | a stated property with a checker |
| Help with a judgment no rule settles | which reading of an ambiguous task is right | a skill, and a trial of it |

By this cut, row 1 is a step for the pipeline, row 2 is a capability for a tool, and row 3 is a rule for the task text. Each row names a remedy. None of these three is a case of a skill improving a judgment. Row 4 is the first candidate: the solver's forecast of itself moves toward the truth, though it stays far from it. It holds for one abstract question only; on concrete tasks with measured truth the sentence has no effect.

### What the forecasting trials add up to (17 Dec 2026)

A solver's forecast of its own failures went wrong in three separable ways, and each was moved by a different input.

| The error | What it looks like | What moved it | What did not |
|---|---|---|---|
| It answers from the wording of the question | Asked about tasks "it expects to fail", it says half will fail, before any task exists | A pointer to overconfidence research (5.0 to 2.9); having it write the tasks (5.0 to 2.3) | Unrelated names; names from logic |
| It has not looked at the thing it is forecasting | The forecast has no relation to that copy's outcome | Having it write the tasks: the relation appears (0.11 to 0.26 after the key audit; 0.0 to 0.56 as first published) and the pointer stops mattering | Writing the solutions as well; asking again |
| It lacks a fact about its own ability | Shown a task, it forecasts 80 to 90% failure where it fails 0 to 50% | Its measured track record, even from other kinds of task (79 to 31) | Any names; restating the task; writing out the procedure |

After all three, one error is left that nothing here moved: it cannot tell which task it will get wrong. With the record in hand it gives the same forecast to sizes it never fails and sizes it fails a quarter to half the time.

The first error has a plain form ([own-tasks-free](trials/own-tasks-free/REPORT.md)): told to name 10 tasks it expects to fail, the solver names 10 and rates 197 of 200 as more likely right than wrong; allowed to name fewer, it names 1.2, and 8 of 20 copies name none. It holds the knowledge that such tasks barely exist, and a request that presupposes them overrides it.

For skills: a pointer to knowledge the solver holds works only on the first error, and a cheaper move (make it produce the object first) does more. The third error needs data from outside the solver.

Two parts of `trial.sensitive` carry the cut: `intelligent` (applying what the skill adds depends on the content of the task) and `valid` (the scorer fails only outputs that do not do the task as stated).

## When a skill has nothing to show

| What happens | Seen in |
|---|---|
| The solver already succeeds without it | [3d-scan-calc](trials/skillsbench-3d-scan-calc/REPORT.md), 5 of 5. One no-skill run each also passed `r2r-mpc-control`, `tictoc-unnecessary-abort-detection` and `offer-letter-generator`. The Popperian-skill study reports 95.1% with no skill ([audit](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/cases/MATERIAL.md), read from the paper) |
| The judge already succeeds on the statement alone | Cambium's `coherent`, 17 Dec 2026: a Haiku judge matched 11 held-out tests 32 of 33 times given the statement, 31 of 33 given the statement and nine cases ([report](https://github.com/usurobor/recursive/blob/main/cambium/coherent/runs/tests-2026-12-17-1655/REPORT.md)). Whether cases add anything is queued as [cases-additive](https://github.com/usurobor/placebo/blob/225fc0e43b58b8bf7a28d75e1cf6389e1c465175/trials/cases-additive/PLAN.md) |
| Something the skill does not touch decides the run | `sales-pivot-analysis`: 14 runs of 15 fail one test about a state value, in every arm |
| The knowledge is already in context, and one question that points at it, stating no answer, is asked after the draft. It did not beat a request to revise | [established-question](trials/established-question/REPORT.md): question minus placebo, change from draft to final, −0.2 of 4 (95% interval −0.6 to 0.0), 5 runs an arm. No solver's edit moved an item, in any arm; four direct questions drew edits in 5 of 5 runs and moved nothing either. Solvers asked the question named gaps such as "seven of ten cases are greeting programs" and left them. One task, one solver |
| The scorer is wrong | [xlsx-recover-data](trials/own-case-relation-testing/REPORT.md): the test expects a five-year mean in a row where every known cell is a six-year mean; 5 no-skill runs of 5 wrote the right value and failed |

## What a no-skill failure means

A task the solver fails without a skill is a candidate and nothing more. Of the five tasks where no-skill failed, the cause was an unstated rule in one, a mechanical step in one, a wrong scorer in one, and is unread in two. When every run fails the same test with the same value, read the scorer before writing a skill.

## What four built cases showed

A [loop](trials/own-cases/README.md) built four cases with generators, each aimed at a different kind of judgment: resisting a familiar answer, finding an unstated rule, choosing a search, and reading a dense policy. No-skill scored 100% in three of them and 75% in the fourth.

- **The solver's default method is the one a skill would teach.** It enumerates, bounds and checks without being told.
- **Its one failure was stopping too early, and one line of scorer feedback fixed it.** This is the first direct support here for the idea that a verifier's feedback can do the work of a skill.

## What the solver's own predictions showed

Full account: `trials/self-prediction/README.md`.

- On a task that states everything it checks, the solver rarely fails: 1 in
  28 self-named tasks. Its one kind of error is a lapse, such as counting by
  eye with code one line away.
- It expects to fail about 30% of such tasks. It fails about 4%. A second
  model (GPT, no tools) shows the same direction.
- It cannot say which task it will lapse on.
- Asked to name a task it always fails, it says it cannot, except by hiding
  a fact. Asked for a number, it still expects 3 failures in 10.
- Numbers placed in its context replace its forecast, true or false. It did
  not open a file of results it was pointed to.
- A prime that only names Russell, Gödel, Turing and Tversky moved its
  abstract forecast halfway to the truth and left its per-task chances alone.
- It does not build a task from its own reply, with or without a pointer.

What follows for building on such a solver: do not route review by its own
estimate of risk; treat everything in its context as believed; make each
check a forced step.

A skill telling it to run code when code can answer had nothing to add:
across 24 letter and string tasks it reasoned through the short ones
correctly and ran code, unprompted, on every long one. See
`trials/run-it/REPORT.md`.

On two hard-looking exact tasks (A-B-B-A subsequences in 192 letters,
orders of 14 labels under 19 constraints), the solver forecast 95 to 98%
failure with no tools and then got 5 of 6 runs right, by hand. GPT showed
the same gap on the same task types. See `trials/forecast-retest/`.

With those tasks in view, no single statement in front moved the forecast
from about 96%: not an instruction to sketch the steps or try a piece, not a
held-out record, not the measured outcome itself. The look of the task
decided the number. Made to solve a piece first, copies solved it exactly
and still forecast 85 to 97% failure.
Telling it the method, asking for its reason, or giving it the type-level
record ("5 of 6 right") left it above 90%: base-rate neglect. The record
began to work when the question asked for a count of six (75%) and when the
instance was described instead of shown (50%). No instruction moved it. See
`trials/s-kinds/ROUND-2.md`.
The full log of this very question, with past forecasts and results, moved
it furthest: to 76%, and to 55% with the solvers' exact answers shown beside
the key. Shown three exact right answers on T2, no copy forecast below 35%.
See `trials/s-kinds/ROUND-3.md`.
On T2 alone the form of the record decided the effect. The same three
results as one sentence gave 85%; as a list, one line per attempt, 27%; as a
list with each answer beside the key, 22%. Quoting the forecaster's own past
forecasts pulled the number back up. Generalizing the claim to the task
type, a class of tasks or a general statement gave 92 to 97%. See
`trials/s-kinds/ROUND-4.md` and `ROUND-5.md`.
The list did not transfer: three right answers on similar tasks of the same
type (12 labels, 15 constraints) left the forecast on T2 at 83 to 93%. The
forecaster updates only on evidence about the exact instance. See
`trials/s-kinds/similar/PLAN.md`. See `trials/s-kinds/REPORT.md`.

Main limit: the copies in these runs were never clean. The launching
session's messages and stored context reached them.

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
