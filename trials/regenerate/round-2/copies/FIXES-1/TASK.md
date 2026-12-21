# How code is written here

- Unix style. The entry function reads top down as a short list of clear steps, each piping its result forward to the next.
- Composed method (Kent Beck). Every function stays at one level of abstraction. The mechanics of a step live a module down.
- A cold reader who reads a call understands what it does without opening it. A function is named for what it gives back.
- Core is the only thing an operation knows. An operation has no input or output of its own; reading and writing go through core.
- The entry function returns the result of the run, explicitly.
- A failure of logic and a failure of the outside world are different things. An operation has no path for the outside world failing: it raises, and the machine in core decides whether to try again.
- A report is a dumb view: data goes in, a template renders it.
- As close to functional programming and its type system as Python allows: shapes as classes, no string dictionaries, no mutation.
- DRY, KISS, YAGNI. Related things sit together. The code is consistent with itself.


# Code that was rejected here, and what replaced it

- The whole operation in one long file; the reader could not see the steps for the mechanics. Fix: the entry file holds the entry function and its steps; the mechanics moved to modules beside it.
- An entry function that passed many parameters down into one helper. Fix: the entry function became the list of steps, each taking the result of the one before.
- A step that only renamed the function it called. Fix: a step does one thing a reader can name, or it is not a step.
- A value named as a constant in one place and written out again in another. Fix: every such value is a named constant, said once.
- A function named for how it works (`check_quotations`) where the caller wanted what it gives. Fix: `get_findings`.
- An entry function that returned a list of changes for someone else to apply. Fix: the operation writes through core and returns that the run succeeded.
- A check after the model call for whether it had failed, with a return of the failure. Fix: the step raises, since the operation can do nothing about it.
- Code bent into an odd form to satisfy a test. Fix: the plain form, and the test was changed.

# The audit

One model reads the repository against the properties in TRAIL.md and reports findings: for each, the file, the property it breaks, one sentence, and a quotation with the file it is quoted from. It may propose a property that is not yet in TRAIL.md, and it names the files it found fine.

A reply that names a file or a property that does not exist is refused, so the model answers again. Each quotation is then looked for in its file. Findings whose quotation is found are reported in AUDIT.md, by file; the others are counted as left out. The commit says how many were kept and how many left out.

The operation's entry is `run(this)` in `ops/audit/run.py`. The instruction for the model and the report's template are given beside it.

Write the Python of the operation in `ops/audit/`. Choose the files and names yourself. The two text files in that folder are given and must not be changed. You may read `core/`, `base/` and `infra/` to use them correctly, and you may not change them. Write complete files. When you are done, stop.
