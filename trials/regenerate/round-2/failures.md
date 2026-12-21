
# Code that was rejected here, and why

- The whole operation in one long file: the reader could not see the steps for the mechanics.
- An entry function that passed many parameters down into one helper: it hid the steps.
- A step that only renamed the function it called: it added a name and no meaning.
- A value named as a constant in one place and written out again in another.
- A function named for how it works (`check_quotations`) where the caller wanted what it gives (`get_findings`).
- An entry function that returned a list of changes for someone else to apply: the reader could not tell whether the run had succeeded.
- Code bent into an odd form to satisfy a test.
