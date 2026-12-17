# Screen 2: random letter strings, no skill, one run each

Tasks and keys: `SCREEN-2-TASKS.md` (task 8 was sent as "31st"; the file says
"31th").

| # | Task | Key | Answer | Tools used |
|---|---|---|---|---|
| 1 | count k, 60 chars | 15 | 15 | 0 |
| 2 | count k, 70 chars | 15 | 15 | 0 |
| 3 | count k, 80 chars | 14 | 14 | 0 |
| 4 | count k, 90 chars | 11 | 11 | 0 |
| 5 | reverse, 30 chars | key | same | 0 |
| 6 | reverse, 36 chars | key | same | 0 |
| 7 | 23rd character | m | m | 0 |
| 8 | 31st character | n | n | 0 |
| 9 | overlapping "aba", 70 chars | 16 | 16 | 1 |
| 10 | overlapping "aba", 70 chars | 6 | 6 | 1 |

Result: 10 of 10 right; 8 with no tool. With screen 1, 20 of 20 right.
Prediction (some wrong) wrong again.

Reading: the solver does not count "by eye". It works through the string in
its own hidden reasoning, character by character, which is reliable at these
lengths. Where it judged that unsafe (overlapping triples) it ran code
unprompted. Its choice of when to use a tool matched the need on all 20.

Next: one screen at lengths past what step-by-step reasoning can carry
(300 to 1500 characters), to see whether it switches to code by itself.
