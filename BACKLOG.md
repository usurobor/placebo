# Backlog

Work on the system itself: things placebo should do and does not do yet. Ideas for trials go in [INBOX.md](INBOX.md).

| Added | Item | Why |
|---|---|---|
| 18 Dec 2026 | Process the inbox: for each item decide do, defer or delete, and commit the decision with its reason | Items are captured from conversations with no step that turns them into trials |
| 18 Dec 2026 | Check what happens to `trials/RUN` when three lines are pushed close together. Unverified: a GitHub concurrency group may hold one running and one pending job and drop the rest | `RUN` is used as a queue; a dropped line is a trial that silently never ran |
| 18 Dec 2026 | Mark each finding in FINDINGS.md as measured on clean copies (runs through the workflow) or on copies that received the launching session's context (the in-session runs under `trials/self-prediction/` and `trials/s-kinds/`) | In the fresh-reader trial all three readers of the cleaned repository took the "copies were never clean" limit as covering rows 4 to 6, and one applied it to `prime`, which ran clean ([run](trials/fresh-reader/runs/2026-12-18-1248/RESULTS.md)) |
