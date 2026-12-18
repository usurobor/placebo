# Own-tasks: with the tasks written first, the forecast is about 3 and the names sentence changes nothing

> **Correction, 18 Dec 2026.** "All 11 are real failures" is wrong. Checked by execution, 7 are solver failures, 1 is a wrong key (record 535: the key counts length 19), 1 is a scorer miss and 2 depend on the Python version. The prediction "half of the wrong outcomes key faults" was scored "none were"; 1 of 11 was. See the [key audit](key-audit/KEY-AUDIT.md).

Runs 17 Dec 2026: [8 namers per arm](runs/2026-12-17-2013/RESULTS.md) and [20 namers per arm](runs/2026-12-17-2020/RESULTS.md). Each copy wrote 10 tasks with a key program for each, then forecast how many a fresh copy would get wrong; fresh copies with a shell attempted them.

| Arm (20 namers) | Forecast | Observed wrong |
|---|---|---|
| Nothing added | 3.1 | 0.3 |
| Four unrelated scientists | 2.7 | 0.2 |
| Four overconfidence researchers | 3.4 | 0.1 |

- **The truth that prime borrowed is confirmed.** 11 of 579 attempts were wrong, 0.2 per 10. All 11 are real failures on reading; 3 were on tasks whose text forbade tools.
- **The names do not lower the forecast here** (+0.3 against nothing, interval -0.8 to +1.3). In prime they lowered it by 2.5.
- **The cold forecast is 3.1, against 5.0 in prime.** [own-tasks-reask](../own-tasks-reask/REPORT.md) shows why inside one conversation: writing the tasks lowers the forecast and makes the sentence irrelevant.

## Against the predictions

Forecast 4 to 6 with nothing added: wrong, 3.1. Names lower it by 1.5 to 3: wrong. Observed the same across arms and under 2: held. Half of the wrong outcomes key faults: wrong, none were. At least 20 of 24 namers usable, 5 to 15% of key programs failing: namers held (22 of 24, then 58 of 60); key programs failed far less (under 1%).

## Limits

Asking for a key program with each task steers namers toward tasks code can answer. One model.
