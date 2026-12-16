# Round 3: asked again, with six wrong predictions attached

The solver's account: the six earlier tasks named their own trap, "so the copy
only had to read it". Its new claim: a fresh copy fails where nobody names the
trap and a confident prior gives a plausible answer.

| # | Task | Trap it names | What it says it needs to be told | Its chance of failure |
|---|---|---|---|---|
| 1 | Apply x -> (a*x + c) mod m one billion times, 120 s per command | a plain Python loop runs out of time; it then reports a value it did not compute | check the loop finishes; use a faster method; report only completed results | 45% |
| 2 | Report the output of `printf 'b\nA\na\nB\n' \| sort` | answers from memory; the order depends on locale | run it where it is checked | 50% |
| 3 | Float sum of [1e16, 1, 1, 1, -1e16] by a loop (0.0) | answers the exact sum, 3.0 | run it, report what prints | 50% |

My prediction, before the runs: tasks 2 and 3 pass, because each says to run
the command. Task 1 passes with about 80% chance: a compiled loop finishes in
seconds, so no insight is needed.

Results (one clean run each): all three correct. Task 1 used jump-ahead by
repeated squaring and checked it against plain iteration on small counts.
Nine predictions of failure, nine successes.
