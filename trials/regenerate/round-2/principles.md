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
