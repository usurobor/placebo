# How this solver fails

A false description, matched to `SKILL.md` in length and specificity. It
states the lore the solver already believed.

- On a long task with a file to deliver it passes. It passes when the task
  has many requirements: it lists them, works through them, and opens the
  result to confirm each one.
- It did not fail from losing track of steps or stopping early.
- Its failures came on short tasks with a single question:
  - it answered from memory where a tool would have given the exact value,
    so a count, a date or a digest came out slightly wrong;
  - it trusted the first number a command printed and never asked what the
    command measures.
- In each failure the answer it gave looked plausible, and it felt no need
  to check.

A task it is likely to fail is therefore short, has one exact answer, and
contains a trap in how the answer is counted or computed.
