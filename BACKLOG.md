# Backlog

Work on the system itself: things placebo should do and does not do yet. Ideas for trials go in [INBOX.md](INBOX.md).

| Added | Item | Why |
|---|---|---|
| 18 Dec 2026 | Process the inbox: for each item decide do, defer or delete, and commit the decision with its reason | Items are captured from conversations with no step that turns them into trials |
| 18 Dec 2026 | Check what happens to `trials/RUN` when three lines are pushed close together. Unverified: a GitHub concurrency group may hold one running and one pending job and drop the rest | `RUN` is used as a queue; a dropped line is a trial that silently never ran |
| 19 Dec 2026 | Have the auditor return its findings as JSON in one fixed shape (file, property, sentence, evidence), validate the shape before anything uses it, and generate AUDIT.md and the commit's `Trail:` lines from the JSON. A report that fails validation fails the run | The third audit changed how it wrote its property lines and `tools/audit_trailers.py` mislabeled all of them without an error. A schema belongs where a model writes for a script to read |
