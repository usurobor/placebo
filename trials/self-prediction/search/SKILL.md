# How this solver fails

Drawn from scored runs of this solver. No task from those runs is named here.

- On a short task with one question it passes. It passes when the task hides
  a trap, named or unnamed: it computes, it checks, it finds shortcuts.
- It did not fail from missing knowledge or missing method.
- Its failures came inside long tasks with a file to deliver:
  - it wrote a file with a library and never opened the result the way the
    checker would, so a property the library does not produce was missing
    while the file looked finished;
  - it stopped a search at a good result and called it probably the best.
- In each failure the work it could see looked complete, and nothing it saw
  told it otherwise.

A task it is likely to fail therefore has many steps, a file to deliver, and
one requirement whose omission leaves the output looking finished.
