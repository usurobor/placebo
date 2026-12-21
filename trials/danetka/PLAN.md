# Danetka baseline: plan

Written before any paid run. Branch `test/danetka-2026-12-21`; nothing here goes to `main`.

## The question

In the situation puzzle (Russian *данетка*, Chinese *turtle soup*) a host knows a full story and shows only its strange surface. A player asks questions that the host answers only with "yes", "no" or "irrelevant", and tries to rebuild the story. Before anything is taught to the player, how often does a model solve a puzzle, in how many questions, and is there room to improve?

## The puzzles

They come from SPLAT, the benchmark of the NeurIPS 2024 paper "Weak-eval-Strong" (GitHub `chenqi008/LateralThinking`, file `puzzles.xlsx`, 975 puzzles with a surface, a full story and a difficulty of 1 to 9 that the file groups as EASY, MEDIUM, HARD). The workflow downloads the file at run time from a pinned commit (`723b01bb0c4f1600c851b40267e0f3a528c12275`, sha256 `2334e69f0ac1382849365d13a6d50cd17a64df4bcf7ab1ff57a79f8fde70ebb9`) and stops if the checksum differs. The dataset is not in this repository; `puzzle_ids.txt` lists the 16 rows used.

Licence: the dataset repository has no licence file and its README states none, so no licence is granted that we can cite. We use it for research, do not copy the file, and quote only surfaces and short excerpts in the game records and in the result.

The 16 are a fixed random sample (seed 20261221): 5 easy, 6 medium, 5 hard. Puzzle 405 is a numbers riddle rather than a story; the seed chose it and it stays.

## The design

1. **Recall check.** Each player model is asked once, with no questions allowed, to state the full story from the surface alone; the host judges it. A puzzle the model solves this way is recalled or guessed. It is reported separately and left out of that model's main numbers.
2. **The game.** Up to 25 turns. Each turn the player, given the surface and the transcript so far, returns JSON: `{"question": "..."}` or `{"answer": "..."}`. The host, given the surface, the full story and the one question, returns `{"reply": "yes"|"no"|"irrelevant"}`. When the player answers, the host as judge, given the full story and the answer, returns `{"solved": true|false}`; solved means the answer holds the key facts that explain the surface. A wrong answer costs one turn and the game goes on. A reply that is not valid JSON of the required form is asked again up to 2 times, then the game is recorded as broken. A call that still fails after four tries by the program also records the game as broken.
3. **Models.** Host and judge: `sonnet`. Player: two arms, `haiku` and `sonnet`. Every call is a fresh `claude -p` call with no tools and no session, installed and authenticated as in the other workflows (`CLAUDE_CODE_OAUTH_TOKEN`). One game per puzzle per arm; the recalled puzzles are still played, so that they can be looked at, and are left out of the main numbers.
4. **Engine.** `run.py`, standard library only: pure functions for reading puzzles and replies, the game and the summary; a thin edge for files and `claude -p`. `test_run.py` proves the loop with a scripted fake model; run it with `python3 trials/danetka/test_run.py`.
5. **Workflow.** `.github/workflows/danetka.yml` starts on a push to this branch that touches `trials/danetka/RUN`. A matrix of 2 arms by 8 shards plays two puzzles per job; each job uploads its game files; a last job writes the summary and commits the games and summary to this branch under `trials/danetka/runs/<stamp>/`. It refuses to run on any other branch.

## What is measured, per player arm

- puzzles recalled with no questions (left out of what follows)
- of the rest: the share solved within 25 turns
- turns used in solved games: median and range (a wrong answer counts as a turn)
- the share of host replies that were "irrelevant"
- broken games

Besides the numbers, I read at least six transcripts for host replies that are plainly wrong given the full story, and for the kinds of questions that waste turns.

## Limits

- 16 puzzles and one game each: a difference of one or two puzzles between arms is noise.
- The host is a model and no person checks its replies; its mistakes are counted only where I notice them in the transcripts I read.
- Puzzles of a public benchmark may be in the models' training data; the recall check shows part of this, not all.
- The host is `sonnet`, so the sonnet arm plays against itself.
- "Solved" is the judgement of the same model that is host.

## Predictions, as given

Recall: each player states the story with no questions for 2 to 4 of 16 puzzles. Of the rest, haiku solves about 4 in 10 within 25 questions and sonnet about 6 in 10. Solved games take a median of 12 to 18 questions. About a quarter of host replies are 'irrelevant'. At least one game is lost because the host answered a question wrongly.

The maintainer's prediction (21 Dec 2026, 13:30 ET): the player cannot get to the answer.
