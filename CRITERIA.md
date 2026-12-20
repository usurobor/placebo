# Criteria

What a trial, a fix and a pattern must satisfy to stay in this repository. Each statement has cases from our own work. Plain statements only: no schema, no runner.

## A trial

1. **It shows a failure, or tests a fix for one already shown.**
   Pass: [own-tasks-free](trials/own-tasks-free/REPORT.md). Fail: [3d-scan-calc](trials/skillsbench-3d-scan-calc/REPORT.md), where the model already passed with no help; such a result is kept as one line.
2. **The task is fair.** A competent person given the same request would get it right.
   Pass: own-tasks-free; a person asked for exactly ten would say "I don't have ten". Fail: [protein-expression-analysis](trials/skillsbench-protein-expression-analysis/REPORT.md); the formulas were right and the file works when opened.
3. **The model is able.** It gets the thing right elsewhere, or when asked directly.
   Pass: own-tasks-free, where it rates nearly all of its ten tasks as passes; [key-errors](trials/key-errors/REPORT.md), where it names its own error exactly.
4. **The copies are clean.** Nothing from the session that launched them reaches them.
   Pass: runs through the workflow, such as [prime](trials/prime/REPORT.md). Fail: the in-session runs under [self-prediction](trials/self-prediction/README.md).
5. **Predictions are committed before the run.**
6. **The scorer is proven, and the result does not hinge on a quirk of it.**
   Pass: key-errors, where the truth is counted by enumeration. Fail: protein-expression-analysis, where a scorer that recalculated the file would pass every run.

## A fix

1. **It reduces the failure against nothing added, and against a placebo of the same shape.**
   Pass: key-errors, 0 of 50 against 10 of 50 (two versions pooled), and, in the later version, 0 of 30 against 5 of 30 with the placebo.
2. **It says whether it adds knowledge.** "Or none" adds none. The model's track record adds a fact the model did not hold.
3. **It works on tasks it was not tuned on.** One partial case: the track record that moved the forecast came from other kinds of task ([forecast-record](trials/forecast-record/REPORT.md)). "Or none" was first found on self-named tasks and then tried on a second set in [quota](trials/quota/REPORT.md): it removed the made-up bugs in code, and the table rows had none to remove.
4. **It does not cause the opposite failure.** Pass: "or none" in [quota](trials/quota/REPORT.md); with all 5 bugs or rows really there, it found 4.62 against 4.65 for "exactly 5".

## A pattern

1. **The failure repeats** on more than one task or more than one model. Pattern 1 holds across four kinds of task ([forecast-record](trials/forecast-record/REPORT.md)). Both patterns rest on Claude Haiku, and neither has been repeated on a second model.
   Fail: "it makes an error it can name" was listed as a third pattern while it rested on one problem ([key-errors](trials/key-errors/REPORT.md)); an audit caught it, and it is a lead until it repeats.
2. **Its three slots are filled:** a trial that shows it, what helped, what did not.
   Pass: "too gloomy about tasks it can do" ([shows](trials/forecast-cells/REPORT.md), [helped](trials/forecast-record/REPORT.md), [did not](trials/forecast-articulate/REPORT.md)).
