# Exemplars

The casebook: well-known frameworks, with verdicts that rest on what their own authors or documentation say. A subject enters only if a reader can open the source and see it. This project's own framework is the subject under test and is kept apart, in [assessments/](../assessments/).

Real frameworks checked against the design properties in [properties/DESIGN.md](../properties/DESIGN.md). Each file is an assessment of one subject: a finding for each leaf property, with located evidence. The properties are defined in [properties/defs/](../properties/defs/). A composite property's verdict is never stored; the script derives it from its parts. A framework that has the property and one that lacks it are two instances of the same type.

`python3 properties/verify.py exemplars/composability/<file>.json` resolves the evidence and prints the verdict for the whole, which is derived from the parts.

## The casebook of a leaf

A leaf property's casebook is every finding about it here: subjects that pass and subjects that fail, each with located evidence. It is never written as a list; `python3 properties/casebook.py` derives it.

A leaf is fully defined when its casebook holds 3 passes and 3 fails, with at least one of each held out. The cases tune the reader's check and the held-out ones test it.

## framework.composable

Combining parts gives a part. It has three parts, all leaves:

| Leaf | Holds when |
|---|---|
| `framework.composable.closed` | Combining two parts gives a thing of the same kind as the parts |
| `framework.composable.uniform` | Every part has the same interface, so any part fits any other |
| `framework.composable.independent` | A part behaves the same wherever it is placed |

| Subject | closed | uniform | independent |
|---|---|---|---|
| [LINQ standard query operators](composable/linq-query-operators.json) | pass | | |
| [JUnit Jupiter extension model](composable/junit-jupiter-extensions.json) | | pass | |
| [JUnit 4 extension points](composable/junit4-extension-points.json) | | fail | |
| [JavaScript promises](composable/javascript-promises.json) | pass | | |
| [JavaScript callback-passing style](composable/javascript-callback-style.json) | fail | | |
| [Hamcrest matchers](composable/hamcrest-matchers.json) (held out) | pass | | |
| [JUnit 4 assertion methods](composable/junit4-assert-methods.json) (held out) | fail | | |
| [JUnit 4 runners](composable/junit4-runners.json) | fail | | |

An empty cell is a leaf not yet assessed for that subject, which counts as unknown.
