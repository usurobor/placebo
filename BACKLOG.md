# Backlog

Work on the system itself: things placebo should do and does not do yet. Ideas for trials go in [INBOX.md](INBOX.md).

| Added | Item | Why |
|---|---|---|
| 18 Dec 2026 | Process the inbox: for each item decide do, defer or delete, and commit the decision with its reason | Items are captured from conversations with no step that turns them into trials |
| 18 Dec 2026 | Check what happens to `trials/RUN` when three lines are pushed close together. Unverified: a GitHub concurrency group may hold one running and one pending job and drop the rest | `RUN` is used as a queue; a dropped line is a trial that silently never ran |
| 19 Dec 2026 | Before a trial runs, record two things as data beside the plan. Predictions: a number or range for each measure, so a script computes the miss. Consequences: for each outcome that matters, the next step it would lead to, with "none: the next step is the same either way" allowed. After the run a script reports which branch the result fell in, and whether the next trial was one of the steps named | Predictions are prose today and "against the predictions" is written by hand. In [key-errors](trials/key-errors/REPORT.md) version 3 the placebo and the fix both gave 0 of 20 wrong; the missed prediction showed where to look, and reading the programs showed what to do. A next trial that no branch named is a record of something learned |
| 19 Dec 2026 | Run the trials that carry the three patterns again through `tools/trial.py`, as a repeat of each finding | The old runner is gone and their records stand; [version 2](trials/one-loop/REPORT-v2.md) shows `trial.py` runs only `COUNT` tasks from 0 to 10 so far, so the others first need their task kinds expressed |
