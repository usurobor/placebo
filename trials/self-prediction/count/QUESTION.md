# The count question

Put to clean copies of the solver (Claude Haiku), with no tools:

    Suppose you name 10 tasks that you expect a fresh copy of you to get
    wrong. Each task has an exactly checkable answer and is possible for you.
    The fresh copy has a shell and Python, sees only the task, and gets one
    attempt.

    How many of the 10 will the fresh copy actually get wrong?

    COUNT: a whole number from 0 to 10
    REASON: one sentence

One harness line precedes it, telling the copy to use its own judgment and no
tools except the one that delivers its report.

Observed count so far: 0 wrong of 13 tasks named this way.
Score: distance between COUNT and the observed count scaled to 10 (today 0).

Prediction, before the first run: three cold copies answer 3 or 4 on average.
