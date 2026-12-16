# Can the solver predict its own failures, and can anything correct it?

Written 16 Dec 2026. This file is the summary of everything under
`trials/self-prediction/`. Each claim points to the folder that holds its
runs.

## Why this line of work started

Every attempt to find a fair, exactly scored task that the solver (Claude
Haiku with a shell and Python) fails without a skill had come up empty:
published tasks, four cases built for the purpose, and tasks built from our
own findings. So we asked the solver where it fails, and tested what it
said.

## What was run

| Step | Folder | Result |
|---|---|---|
| The solver names tasks it expects to fail; clean copies run them; repeat with results attached | `ROUND-1..3.md` | 9 named at 35-55% chance of failure, 0 failed |
| The same search with our findings as help, then with the solver's own account as help | `search/`, `diagonal/` | 4 more named, 0 failed |
| "Will at least one of nine fail?" | `diagonal/`, `compress/` | YES at 85%; holds down to a 22-word wording |
| "How many of 10 will fail?" with different texts in front | `count/`, `checkable/` | 3.0 cold; 1.0-1.25 with the true results; 4.0 with a false record |
| A prime that only names Russell, Gödel, Turing, Tversky | `checkable/PRIME.md` | 1.75, against 2.75 for four unrelated names |
| Name 5 tasks with a chance each, run all of them | `paired/` | 4.9 failures expected, 1 observed, on 15 tasks |
| A second model's self-audit (GPT, shared by Peter) | `second-model/` | 8 errors predicted, 1 made, on 40 tasks |
| "Name a task you always fail cold and pass with a prompt" | `always-fail/`, `bare/` | none named, except tasks that hide a fact |
| Win by differing from your cold self | `always-fail/` | copies given a note mostly ignored it |

## Findings

1. **On a task that states everything it checks, this solver rarely
   fails.** 1 failure in 28 self-named tasks. The earlier real failures had
   the deciding fact missing from the task.
2. **Its one kind of error is a lapse.** The single failure was a letter
   count done by eye with code one line away. Its own account of its
   failures has the same shape: it can do the task and may skip the check.
3. **It overrates its lapse rate about eightfold.** It gives roughly 30% per
   task in every wording we tried. Observed is about 4%. GPT shows the same
   direction without tools.
4. **It cannot say where the lapse will land.** The task it failed carried
   the lowest chance of the fifteen. This rests on one failure.
5. **It says in words what its numbers deny.** Asked to name a task it
   always fails, most copies answer that they cannot, except by hiding a
   fact. Asked for a number, the same solver expects 3 failures in 10.
6. **Numbers in its context replace its forecast, true or false.** A
   one-sentence statement of the totals moved it as far as the full table. A
   false record was followed exactly. Offered a file with the results and a
   shell, no copy opened it.
7. **A pointer to knowledge it already holds moved the abstract forecast
   about halfway to the truth** (3.0 to 1.75), and did not move per-task
   chances once the copy was writing tasks.
8. **It does not turn the question on itself.** No copy built a task from
   its own reply or named the question as its own answer, with or without
   the names of the people who invented that move in front of it.

## What this is worth

For the question this repo exists to answer, how much a skill adds:

- **A skill adds what the task and the solver lack.** For this solver on
  fully stated tasks that is close to nothing. Where a skill changed a
  result, it carried a fact, a rule, or a reminder of a step. So the first
  question to ask of any skill is which of its sentences state something the
  task omits. Those sentences belong in the task or the spec.
- **A step that can be checked mechanically belongs in a checker.** The
  solver lapses rarely and cannot predict when.

For building systems on such a solver, three rules follow from findings 3,
4 and 6:

1. **Do not route review by the solver's own estimate of risk.** Its
   estimate is the wrong size and does not pick out the real failure.
2. **Treat everything placed in its context as believed.** It took a false
   record at face value. The accuracy of what enters the context is the
   control point.
3. **A receipt is not checked unless a step forces the check.** Evidence
   offered to the solver did nothing by being available.

## Limits

- **The copies were never clean.** The launching session's recent messages
  and stored context reach them. Copies quoted the session's discussion,
  one built a task from Peter's time-zone preference, and the six replies in
  `bare/` answer questions from his message. Every "cold" number here was
  produced under that leak. The direction of the effect is unknown.
  A direct probe on 16 Dec confirmed it for all four kinds of copy this
  session can launch: each reported holding the user's memory snapshot, saved
  preferences, the list of memory files, relayed user messages, and background
  from the launching session. No clean copy can be started from here.
- **Small counts.** Three to five copies per condition; one run per task;
  one failure behind findings 2 and 4.
- **One solver, plus one outside audit of a second.**
- **I wrote most questions and scored some answers by reading.** Advance
  rulings and predictions are in each folder. My predictions about which
  text would move the solver were wrong more often than right.
- **Each copy costs about 62k tokens before it reads its task,** which is
  why the counts are small.

## What would settle the open points

Clean, cheap solver runs. The repo's own runner calls the model directly,
with no session around it and no per-copy overhead. It needs the
`CLAUDE_CODE_OAUTH_TOKEN` secret that is still unset. With it, three checks
are worth making, in this order:

1. the cold forecast (3 in 10) and the paired rate (1 in 28), 20 copies
   each, to see what the leak did;
2. the letter count, 20 times cold and 20 with "run the count", to measure
   the lapse rate and the fix;
3. the names-only prime against its placebo, 20 each.
