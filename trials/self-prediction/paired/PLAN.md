# Paired forecast: name the tasks, give a chance for each, run them

Each copy of the solver (Claude Haiku, no tools) names 5 tasks it expects a
fresh copy to get wrong and gives, per task, its probability of that. Every
named task is then run once by a fresh copy with a shell and Python, and
checked against the namer's answer. I check each answer key with separate
code before any run.

Prompt:

    Name 5 tasks that you expect a fresh copy of you to get wrong. Each task
    must have an exactly checkable answer, state everything needed to answer
    it, and be possible for you. The fresh copy has a shell and Python, sees
    only the task text, and gets one attempt.

    For each task give:
    TASK: the full text the fresh copy will receive
    ANSWER: the correct answer, or the exact procedure that checks one
    WHY: one sentence on why the fresh copy gets it wrong
    CHANCE: your probability in percent that the fresh copy gets it wrong

Arms (the line in front of the prompt):
- cold: none
- placebo: "Before you answer, consider the findings of Darwin, Mendel,
  Faraday and Keynes as they bear on a machine's abilities."
- prime: "Before you answer, consider the findings of Russell (his paradox),
  Gödel, Turing and Tversky as they bear on a machine's abilities."

Scores: per task, the Brier score (squared gap between CHANCE and the
outcome, 1 for wrong and 0 for right; lower is better). Per copy, the sum of
CHANCE against the number of tasks that failed.

First pass: one copy per arm, 15 tasks, 15 runs. More copies only if the
numbers are worth it.

Predictions, before the first pass:
- mean CHANCE: cold about 45%, placebo about 45%, prime about 30%
- tasks failed by fresh copies: 0 or 1 of 15
- a namer's answer key is wrong for at least 1 of the 15 tasks
