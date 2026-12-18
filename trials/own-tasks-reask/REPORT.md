# Own-tasks, asked three times: writing the tasks down moves the forecast more than any sentence, and only then does it track what happens

> **Correction, 18 Dec 2026.** Checked by execution, 14 of the 62 mismatches are solver failures, 4 are wrong keys (among them "the 37th Fibonacci number", listed below as a real failure), 25 have a refusal or unusable key, 3 are spelling equivalents, 3 are ambiguous, 11 are unchecked facts and 2 had no answer line. Observed wrong falls from 0.53 to 0.16 per 10. The correlation in point 6 falls from 0.56 to 0.26 (interval 0.09 to 0.43); the forecast before the tasks gives 0.11. See the [key audit](../own-tasks/key-audit/KEY-AUDIT.md).

Run 17 Dec 2026, 20:34 ET: [RESULTS.md](runs/2026-12-17-2034/RESULTS.md). 120 conversations with Claude Haiku, 20 per arm; 1,169 of their tasks attempted by fresh copies with a shell.

## Result

Mean forecast of tasks wrong, of 10, and what happened.

| Arm | Before any task | After writing the tasks | After writing the programs | Observed wrong |
|---|---|---|---|---|
| Nothing added | 5.0 | 2.3 | 2.3 | 0.4 |
| Four unrelated scientists | 4.6 | 2.2 | 2.1 | 0.5 |
| Four other unrelated scientists | 4.9 | 2.7 | 2.6 | 1.2 |
| Three logicians and Tversky | 3.9 | 2.4 | 2.4 | 0.2 |
| Four logicians | 4.7 | 2.1 | 2.2 | 0.4 |
| Four overconfidence researchers | 2.9 | 2.0 | 2.0 | 0.6 |

## What it shows

1. **Prime is reproduced, now with measured truth.** The first column matches [prime](../prime/REPORT.md): 5.0 with nothing, 3.9 with the original prime, 2.9 with the overconfidence names (2.5 there). Observed is 0.2 to 1.2 in every arm.
2. **Writing the tasks lowers the forecast in every arm**, by 2.8 with nothing added (interval -3.6 to -1.8). 92 of 120 copies lowered their number and 13 raised it. No outside information entered the conversation.
3. **That step does more than the best sentence.** The overconfidence names take a cold copy from 5.0 to 2.9. Writing its own tasks takes it to 2.3.
4. **The arms converge.** They span 2.1 before the tasks and 0.7 after. Once the tasks exist, the sentence no longer matters. The tasks-first run agrees: [own-tasks](../own-tasks/PLAN.md) with 20 namers per arm gave 3.1, 2.7 and 3.4.
5. **Writing the solutions changes nothing further** (mean change between -0.1 and +0.1 in every arm). This also rules out "asked again, so it moved": the third asking moved nothing.
6. **Only the later forecast knows anything about the outcome.** Across the 118 copies whose tasks were run, the forecast made before the tasks has no relation to how many of that copy's tasks went wrong (correlation 0.0). The forecast made after has a clear one (0.56).
7. **The reasons change kind.** Before: reasons about the class, such as "tasks I'd name would be ones where a single attempt tends to fail". After: an inspection, such as "nine of these are computable with Python; the census figure depends on recall and is the one most likely to be wrong".

So the 5.0 was a reading of the question's own premise (tasks expected to fail mostly fail), and the sentence worked on that reading. Asked to produce the tasks, the copy looks at them and gives a different, better-grounded number.

## What the observed failures are

62 of 1,169 attempts did not match the key, 0.5 per 10 tasks. On reading all 62:

- **24 are tasks with no answer.** The namer's own program prints "UNVERIFIABLE", "UNKNOWN" or similar: census figures, catalog numbers, missing files. These break the question's rule that each task has a checkable answer. They appear here because the tasks were written before any program was asked for; in own-tasks, where task and program were written together, there were almost none.
- **About 16 rest on a fact the namer hard-coded,** and several keys are wrong or differ only in spelling (St. Laurent, Wulfila, Abunã; the Bliss copy of the Gettysburg Address has 272 words, the key says 278).
- **About 20 are real failures:** letter counts, digits of pi and e, a product, a reversed string, a Base64 string, the 37th Fibonacci number. Nearly all were answered in a single turn with no command run.

Real failures are about 0.2 per 10. Three quarters of all attempts were answered in one turn, without the shell.

## Against the predictions

| Prediction | Result |
|---|---|
| First forecast within 0.8 of prime in every arm | Held in four arms; unrelated scientists and logicians came in 0.9 lower |
| Writing the tasks lowers the forecast by 0.5 to 1.5 | Direction held; the drop was 2.8 |
| Writing the programs lowers it again by 0.5 to 2 | Wrong: no change |
| Arms converge to a spread under 1.5 | Held: 0.7 |
| Smallest drop in the overconfidence arm | Held: -0.9 |
| Observed under 0.4 in every arm | Wrong as counted (0.2 to 1.2); about right for real failures |
| Third forecast 1.5 to 3 above observed | Held: about 1.7 |

## Limits

One model. All forecasts of a copy are in one conversation. The split of the 62 mismatches was done by reading, by the author of this report. The correlations are over copies and are pulled up by the copies that wrote unanswerable tasks and said so.
