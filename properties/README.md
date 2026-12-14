# Property library

The design goals of this framework, and what it deliberately leaves aside, are in [DESIGN.md](DESIGN.md).

Properties used across skills, written once, each with typed parameters, a script that resolves it, and a question for a reader where judgment is needed.

A property here works like a type in code. You ask for an instance by name, the instance is data, and the checking is already written.

## What is in it

| Property | Parameters | Script does | Reader does |
|---|---|---|---|
| `Evidence.code` | claim; repo, commit, path, lines begin to end | Fetches that commit and prints those lines | Judges whether the lines support the claim |
| `Evidence.pdf` | claim; url, sha256, page, quote | Confirms the file's hash and that the quote is on that page | Judges whether the quote supports the claim |
| `Evidence.web` | claim; url, retrieved date, quote | Not written yet | Same |
| `Evidence.run` | claim; commit, path in this repository | Confirms the path exists at that commit | Same |
| `GitRepo.alive` | repo, within_months | Reads the latest commit date and gives the verdict | Nothing |
| `GitRepo.licensed` | repo | Finds the licence file and gives the verdict | Nothing |

Names read `Family.member`. `Evidence` is one type, and `code`, `pdf`, `web` and `run` are its kinds of locator. `GitRepo` is a subject, and `alive` and `licensed` are facts about it.

The types are in [library.cue](library.cue). The four evidence properties are one type, `#Evidence`, with a locator per kind of source. A new kind of source adds one locator and one resolver function.

## Leaves and composites

A property is one type with two forms ([defs/](defs/)):

- a **leaf** is settled by checks, each by script or by reader;
- a **composite** is settled by other properties. `all_of` is the first combinator: the composite holds when every named property holds.

Both forms answer the same question about a subject (pass, fail or unknown, with evidence), so a composite can be a part of another composite. `framework.composable` is the first: it is `all_of` closure, shared type and independence.

A property's name is a predicate about its subject, so it reads as an adjective: `framework.composable`, `git-repo.alive`. A leaf is fully defined when its casebook, the findings about it in [exemplars/](../exemplars/README.md), holds 3 passes and 3 fails with one of each held out.

Combining verdicts follows precedence: any fail gives fail, otherwise any unknown gives unknown, otherwise pass. Verdicts are never averaged, and the parts' evidence is kept.

## A change that applies a rule becomes a property with a case

When a change to this repository applies a rule that would apply again, the rule is written as a property and the change is its first case: the commit's parent fails it and the commit passes it. Git already holds both sides, so the case is one line in the commit message:

    Property: property.predicate_named

A later commit can record an earlier one with `Property-Applied: <name> <commit>`. `python3 properties/casebook.py` reads these trailers and lists them beside the cases from other frameworks, marked "own history".

Two limits. A typo fix or a one-off choice is not a rule and gets no property. And a case from our own history carries our own verdict: it is sound for conventions that are ours to set, such as naming, and it is no evidence that a design is good in general. That needs cases from outside.

## Using it

Tell a model: "When you state a decision about someone's code, give each claim as `Evidence.code`." It returns instances like those in [examples/](examples/). Then:

    python3 properties/verify.py properties/examples/evidence-code.json

prints the exact lines found at each locator, or says the locator does not resolve. A reader, human or model, then needs only those lines and the claim.

## Rules

1. **A property enters when it has been written twice.** The second use is the reason to share it.
2. **Parameters are what a script needs to resolve the instance,** and nothing a reader could work out from them.
3. **Script first.** Whatever a script can settle, it settles. The reader gets the smallest text that still needs judgment.
4. **A check's verdict is data.** `GitRepo.alive` failing is a result. Only "could not run" is an error.
5. **Borrow the format where one exists.** A GitHub permalink carries the same four parameters as `Evidence.code`.
