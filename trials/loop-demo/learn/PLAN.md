# Do rejections fall when the reviewer's rulings are kept and shown?

**Question.** Writers write code for a sequence of tasks. A reviewer holding the maintainer's standard rejects an answer that breaks the task's preference and says in one sentence what to do instead. If later writers are shown those sentences, are fewer of their answers rejected? Does a short general form of the sentences do as well as the list?

## Seats

- **Writer** (`sonnet`, one fresh call for each task): sees what its arm shows, then the task, then "Write the code. Then, in at most three sentences, say anything a reviewer should know."
- **Reviewer** (`sonnet`, two fresh calls for each answer): sees `STANDARD-3.md` (preferences 2, 5 and 6 of `../STANDARD.md`, numbered 1 to 3), the task and the answer. It never sees the arm or what the writer was shown.
- An answer is **rejected** when both calls say the task's own preference is broken. Then the first call's one-line gist of the task and its ruling are kept.
- Every call is its own `claude -p` process in its own empty directory, with no tools and no kept session.

The three preferences: 1, an entry function is a list of steps; 2, two kinds of failure, never mixed; 3, the field's tool before our own.

## Tasks

24 tickets, 8 for each preference, each in its own invented project (`tasks.json`; `key.json` says what passes and fails; writers see neither the key nor the standard). Before any game, 2 blank writers answer each task. A task stays only if at least one of the two answers is rejected. Failed tasks are replaced and checked again, at most twice. If fewer than 6 tasks for any preference pass after that, the run stops.

## Arms

| arm | writers are shown |
|---|---|
| NONE | nothing |
| RAW | every record kept so far in the game, as "Earlier rulings of the maintainer:" |
| GENERAL | those records rewritten as general rules of at most 120 words after each new one |
| PLACEBO | under the same heading as RAW, as many records as RAW had kept at that point, about other matters (`placebo.json`) |

PLACEBO separates two explanations of a drop in RAW: what the rulings say, and the mere fact of being shown a growing list of rulings, which may make a writer more careful.

Two orders of the 24 tasks (seeds 1 and 2), the same for every arm: 8 games. Tasks, standard and prompts do not change after the first game begins.

## What is counted

- Rejections in each third of the sequence, per arm, summed over the two orders (out of 16).
- Rejections by how often the preference has been met in that game: 1st and 2nd time, 3rd to 5th, 6th to 8th.
- The same counts when either reviewer call is enough.
- Words shown to the writer at the end of each game.

## Limits

A model reviews and plays the maintainer. The tasks were written by a model that knew the standard and were kept only if blank writers failed them, so the starting rate is high by construction. 2 orders, three preferences, short tasks in invented projects, one writer for each step.

## Claude's predictions, written before any paid call

- NONE: rejected in 60 to 80% of tasks in every third.
- RAW: about the same as NONE in the first third, 30% or less in the last third.
- GENERAL: within 15 points of RAW in the last third, shown a text at most a third as long.
- PLACEBO: within 15 points of NONE in every third.
- In RAW and GENERAL, a preference met for the 6th to 8th time is rejected at most a third as often as when met for the 1st or 2nd.
