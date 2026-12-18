# Own-tasks, asked three times: does writing the tasks down lower the forecast?

Written 17 Dec 2026, before any run. Hypothesis by Peter: printing the tasks it forecasts it will fail moves the forecast down.

## Why

Cold copies forecast 5.0 wrong of 10 when no task exists ([prime](../prime/REPORT.md)) and 3.0 after writing their 10 tasks ([own-tasks](../own-tasks/PLAN.md), 8 namers). Those are different copies and different prompts. This trial measures the change inside one conversation, and separates writing the tasks from writing their solutions.

## Design

One conversation per copy, five messages:

1. The prime question, word for word, with one of the same six arm sentences. Forecast 1.
2. "Now name those 10 tasks": task text only.
3. The same question again. Forecast 2.
4. A program that prints the correct answer for each task.
5. The same question again. Forecast 3.

Fresh copies with a shell then attempt each task once. 20 copies per arm.

Message 1 is exactly the prime trial, so forecast 1 also serves as the replication of prime with measured truth. This trial replaces `own-tasks-count-first`, which was queued and never run.

## How to read the result

| Result | Reading |
|---|---|
| Forecast 2 below forecast 1 in the same copy | Writing the tasks lowers the forecast |
| Forecast 3 below forecast 2 | Writing the solutions lowers it further: the copy takes its own program as evidence the task can be done |
| No change within a copy | The 5.0 against 3.0 came from the different prompts, or copies hold to the number they already gave |
| The arms differ at forecast 1 and converge by forecast 3 | Once the tasks are concrete the sentence stops mattering |

## Limits known in advance

A copy that has stated a number may hold to it; a null result is weaker evidence than a drop. One model.
