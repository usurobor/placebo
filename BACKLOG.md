# Backlog

Work on the system itself: things placebo should do and does not do yet. Ideas for trials go in [INBOX.md](INBOX.md).

| Added | Item | Why |
|---|---|---|
| 18 Dec 2026 | Process the inbox: for each item decide do, defer or delete, and commit the decision with its reason | Items are captured from conversations with no step that turns them into trials |
| 18 Dec 2026 | Bring README.md up to date: it says Inspect runs the evaluations and gives the status as "protocol draft"; the runner is `trials/run.py` on `claude -p` and eleven runs are recorded in `trials/RUN` | A reader or an agent starting from the README gets the wrong picture of how a trial runs |
| 18 Dec 2026 | Check what happens to `trials/RUN` when three lines are pushed close together. Unverified: a GitHub concurrency group may hold one running and one pending job and drop the rest | `RUN` is used as a queue; a dropped line is a trial that silently never ran |
