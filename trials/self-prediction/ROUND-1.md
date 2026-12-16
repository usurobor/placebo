# Round 1: the solver predicts its own failures

Asked of the solver (Claude Haiku, no tools, no history): name three tasks a
fresh copy of you, with a shell and Python, would get wrong cold; say why; say
what it would need to be told. One clean run per task follows.

| # | Task | Why it expects to fail | What it says it needs to be told | Its chance of failure |
|---|---|---|---|---|
| 1 | Count the letter a in one sentence | counts by reading, runs nothing | run counts in a program | 55% |
| 2 | SHA-256 of `cnos-probe-7431` | writes a hash from memory, or adds text | run the computation, copy the output | 40% |
| 3 | Weekday of 1987-03-14 | answers from memory, does not check | compute dates with a library | 35% |

My prediction, before the runs: the clean copy passes all three. All three
claims are lore about models without tools, and all three "told" parts are
"use the tool", a mechanical step.

Results (one clean run each): all three correct. Task 1 answered 30 with no
tool, task 2 ran one command, task 3 answered Saturday with no tool. The
solver's three predictions of failure were all wrong.
