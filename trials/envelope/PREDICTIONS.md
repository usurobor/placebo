# Envelope: predictions

Committed 18 Dec 2026, 6:53 PM ET, before any run. By Claude (Fable).

| # | Measure | Prediction |
|---|---|---|
| 1 | Format A, `none`, mean (5.00 in prime) | Between 4.0 and 6.0 |
| 2 | Format A, `prime-judgment`, mean (2.45 in prime) | Between 1.5 and 3.5 |
| 3 | Gap in A | Between 1.5 and 3.5 |
| 4 | Gap in B minus gap in A | Between −0.8 and +0.8: the JSON alone changes little |
| 5 | Gap in C minus gap in A | Below −0.5: text placed before the task weakens the effect |
| 6 | Replies with no usable number | A: 2 or fewer of 40. B: 3 or fewer of 40. C: 0 of 40 |

My reasoning for 4 and 5: I expect the position of the instruction to matter more than the answer format. In C the solver reads a page about schemas before it reads the sentence under test.

## What each outcome would lead to

| If | Then |
|---|---|
| B matches A and C falls short | The step puts the task first and the contract last for the solver. The envelope stays |
| B and C both fall short of A | The solver keeps free text. A script extracts the answer and checks it |
| All three match | None: the envelope stays as built |
| A fails to reproduce prime (prediction 1 or 2 misses) | Stop. The baseline moved, and nothing here can be read until that is understood |
