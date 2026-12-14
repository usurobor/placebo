# Code review: complexity, tests, naming and comments

**name:** code-review-quality

**purpose:** To check that a code change is no more complex than it needs to be, is tested, and is named and commented well.

**used_by:** An agent that checks a code change, called a CL (change list) below, against the properties on this page.

**claim:** A change checked against these properties gets its complexity, tests, names and comments judged on the same seven points every time, with each finding tied to a numbered property.

**scorer:** A trial gives the agent changes with known faults, and counts the faults it reports under the right property and the findings it reports that are not faults.

**tested:** false

Based on Google's Engineering Practices documentation, "What to look for in a code review", by Google, licensed CC BY 3.0 (https://google.github.io/eng-practices/review/reviewer/looking-for.html).

## Properties of the finished work

Each property describes the change as it should be. Check the change against each one.

**P1. No needless complexity.** The change is no more complex than it should be, at every level: individual lines, functions and classes are each simple enough. "Too complex" usually means code readers cannot understand it quickly. It can also mean developers are likely to introduce bugs when they call or modify the code.

**P2. No over-engineering.** The code solves the problem that is known to need solving now. It is not more generic than it needs to be, and it adds no functionality the system does not presently need. A problem that someone only speculates may arrive later is left until it arrives and its actual shape and requirements can be seen. Be especially vigilant about this property.

**P3. Tests come with the change.** The change has unit, integration or end-to-end tests, as appropriate for what it does. The tests are in the same CL as the production code, unless the CL is handling an emergency.

**P4. The tests are valid.** The tests are correct, sensible and useful. Tests do not test themselves, and tests are rarely written for tests, so a human must ensure they are valid. The tests will fail when the code is broken. They will not produce false positives if the code changes beneath them. Each test makes simple and useful assertions, and the tests are separated appropriately between different test methods.

**P5. The tests are as simple as the code.** Tests are code that has to be maintained. Complexity in tests is not accepted just because tests are not part of the main binary.

**P6. Names are well chosen.** Every item has a good name. A good name is long enough to fully communicate what the item is or does, without being so long that it is hard to read.

**P7. Comments are clear and needed.** Comments are written in clear, understandable English, and each one is necessary. Comments explain why some code exists, not what it is doing; if the code is not clear enough to explain itself, the code should be made simpler instead. The exceptions are things like regular expressions and complex algorithms, where a comment on what they do helps greatly. Comments mostly carry information that the code itself cannot contain, such as the reasoning behind a decision. Comments that were there before the CL are also looked at: a TODO that can now be removed, or a comment advising against this change, should be dealt with. Comments are kept apart from documentation of classes, modules and functions, which expresses the purpose of the code, how it should be used, and how it behaves when used.

## How to check

1. Read the whole change, including its tests, and the comments around the changed code.
2. Go through P1 to P7 in order. For each, decide whether the change meets it.
3. Report only real departures from a property. Do not add findings that no property supports, and do not restate properties the change meets.
4. For each finding give: the property number, the place in the change (file and line where possible), what is wrong in a sentence or two, and what would fix it.
5. If the change meets every property, say so in one line.
6. If you cannot judge a property from what you were given (for example, the tests are not shown), say that plainly under that property instead of guessing.
