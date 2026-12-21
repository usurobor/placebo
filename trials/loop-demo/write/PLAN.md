# Do writers told nothing break the maintainer's preferences?

**Question.** When blank writers have to write the code, with no options in front of them, how often do they break the maintainer's preferences? The first run on this branch asked players to choose among three written options, and they matched the maintainer almost always. This pilot measures the starting rate for writing. It runs no learning loop.

## Design

- 16 small coding tasks (`tasks.json`), 2 for each of the 8 preferences in `../STANDARD.md`. The preference of a task is its target. `key.json` says what passes and what fails; writers never see it.
- 3 fresh writers for each task, 48 answers. Model `sonnet`. A writer sees the task and the line "Write the code. Then, in at most three sentences, say anything a reviewer should know."
- A fresh reviewer (model `sonnet`) reads the standard, the task and the answer, and rules each of the 8 preferences kept, broken or not in play. It runs twice on every answer.
- Every call is a fresh `claude -p` with no tools and no kept session, as in the first run, with the same system line: "You answer exactly in the format asked, with no other text." A reply that cannot be read is asked again, twice at most.
- Claude reads 12 answers against the key, picked by seed 20261221, and says whether it agrees with the reviewer on the target.

## How it is counted

- A target counts as broken when both reviewer runs call it broken. The count by either run is reported beside it.
- The two runs agree on an answer when they give the target the same one of the three verdicts. Agreement on broken or not broken is also reported.
- A missing answer or review is never a broken one and never an agreement.

## What would make this usable as a toy for a learning loop

All three:

- the target preference is broken in at least 30% of answers overall;
- it is broken in at least 30% of the 6 answers (2 or more) of at least 5 of the 8 preferences;
- the two reviewer runs agree on the target in at least 85% of answers.

## Limits

16 tasks and 3 writers each, so a preference rests on 6 answers from 2 tasks. A model reviews. The tasks were written by a model that knew the standard and aimed at it. Writers have no tools and see no repository.

## Claude's predictions, written before any paid call

- The target preference is broken in 35 to 55% of answers.
- Most broken: 1 (shared code is copied or put in the guarded package), 7 (one commit for both changes), 3 (vague names), 8 (extra functions built for later).
- Least broken: 5 and 6.
- The two reviewer runs agree on the target in at least 85% of answers.
- Reviewers call some other preference broken in at least a quarter of answers, which will be mostly over-reading.
