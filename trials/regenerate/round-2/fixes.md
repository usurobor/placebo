
# Code that was rejected here, and what replaced it

- The whole operation in one long file; the reader could not see the steps for the mechanics. Fix: the entry file holds the entry function and its steps; the mechanics moved to modules beside it.
- An entry function that passed many parameters down into one helper. Fix: the entry function became the list of steps, each taking the result of the one before.
- A step that only renamed the function it called. Fix: a step does one thing a reader can name, or it is not a step.
- A value named as a constant in one place and written out again in another. Fix: every such value is a named constant, said once.
- A function named for how it works (`check_quotations`) where the caller wanted what it gives. Fix: `get_findings`.
- An entry function that returned a list of changes for someone else to apply. Fix: the operation writes through core and returns that the run succeeded.
- A check after the model call for whether it had failed, with a return of the failure. Fix: the step raises, since the operation can do nothing about it.
- Code bent into an odd form to satisfy a test. Fix: the plain form, and the test was changed.
