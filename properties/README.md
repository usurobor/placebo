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

## What an evidence record keeps

The record is the receipt. It must stay readable after its source is gone.

- **The quote and its attribution are the evidence.** The source's exact words, the document's title and its publisher sit in the record. A reader can weigh the claim from the record alone.
- **The locator is how the quote is verified.** A URL, an archived copy, a file hash and page, or a commit and lines. Verification is strongest while the source lives.
- **Losing the source lowers the grade and keeps the evidence.** The resolver then reports "quote kept, not verifiable today", with the day it was last seen. It never drops the record.
- **The quote carries the fact where a short quote can.** It stays under 15 words, out of respect for the source's copyright. Where the fact needs more, the claim states it in our words and the quote marks the place.
- **Pinned sources lose nothing.** A commit hash or a file hash identifies the exact text for as long as any copy exists.

## Atoms and compounds

A property is a directory under [defs/](defs/), and its name is its path, and the file does not repeat it: `framework.composable.closed` lives in `defs/framework/composable/closed/`. The layout is fixed:

    property.yaml          the definition
    cases/<subject>.yaml   subjects that pass or fail it, each with its quoted receipt; shown to a model to teach the property
    tests/<subject>.yaml   the same type; never shown, and what a run is scored on

Files are YAML, checked against the types in `library.cue`: `#Property` for the definition and `#Case` for a case, which holds the subject, the verdict, how it passes or fails, and one `#Receipt` (the quoted words and who said them, then where to verify them). Why a case was added, edited or deleted is in the history: the commit carries a line `Lesson: <atom> | <subject> | <action> | <why>`, and `casebook.py` prints those lines under the property.

The directory serves two readers. A **generator** takes the statement, the reason and the cases, and makes something that has the property. A **verifier** takes the statement and a subject and returns a finding; it is scored on the tests. `compile.py <name>` renders both prompts into one trial file.

The definition is one type with two forms:

- a **atom** has a name, a statement, a reason, and who settles it: a reader or a named script. The statement is the whole property and the only thing a reader is asked; `compile.py` puts it in one fixed template and the answer is one finding (verdict, mechanism, quote). A statement too loose to judge by is fixed in the statement. Passing and failing examples live in the casebook;
- a **compound** is settled by its parts, which are the properties in the directories beneath it: it holds when every part holds. The file lists nothing; the tree is the list.

Both forms answer the same question about a subject (pass, fail or unknown, with evidence), so a compound can be a part of another compound. `framework.composable` is the first: its parts are closed, uniform and independent.

A property's name is a predicate about its subject, so it reads as an adjective: `framework.composable`, `git-repo.alive`. An atom is fully defined when `cases/` holds 3 passes and 3 fails and `tests/` holds 5 passes and 5 fails.

Combining verdicts follows precedence: any fail gives fail, otherwise any unknown gives unknown, otherwise pass. Verdicts are never averaged, and the parts' evidence is kept.

## What a failed check asks for

A property tree changes in three ways: a part is added, deleted, or kept with its statement changed. Which one follows from the check that failed, so the decision needs no rule of its own.

| Check that fails | On | What it asks for |
|---|---|---|
| `compound.sound.complete` | a breakdown | add the missing part |
| `compound.sound.relevant` | a part | delete it, or move it to the parent it serves |
| `compound.sound.distinct` | a pair of parts | delete one, or merge them |
| `compound.sound.general` | a part | delete it: it was shaped around one case |
| `atom.sound.singular`, `verifiable`, `necessary` | a statement | keep the part and rewrite the statement |
| `case.fit` | a case | delete the case |
| `casebook.diverse` | a casebook | add cases of another kind |

A part that passes every check is kept as it is.

## A change that applies a rule becomes a property with a case

When a change to this repository applies a rule that would apply again, the rule is written as a property and the change is its first case: the commit's parent fails it and the commit passes it. Git already holds both sides, so the case is one line in the commit message:

    Property: property.predicate_named

A later commit can record an earlier one with `Property-Applied: <name> <commit>`. `python3 properties/casebook.py` reads these trailers and lists them under the property as decisions made here. They are not counted as casebook cases.

Two limits. A typo fix or a one-off choice is not a rule and gets no property. And a decision made here records what we chose and when; the casebook that defines and tests a property holds only well-known subjects whose sources a reader can open.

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

## What makes a good one

The schema checks shape. Two properties check quality, one per form, and their part names follow requirements engineering (ISO/IEC/IEEE 29148, characteristics of individual requirements and of a set), where a property is called a requirement:

- `atom.sound`: `singular`, `verifiable`, `necessary`, `exemplified`. The last has no counterpart in the standard.
- `compound.sound`: `relevant`, `distinct`, `complete`.
