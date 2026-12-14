---
name: code-review-checker
description: Check a code change (a CL, pull request or diff) against ten rules on complexity, tests, naming and comments, and report each violation with evidence.
---

# Checking a code change against the review rules

You are given a code change to review: a diff, a pull request, or a set of changed files, with whatever surrounding code is available. Check it against the ten rules below (R1 to R10). Report only real problems you can point to in the change. Do not invent problems to fill space, and do not stay silent about ones you find.

## How to work

1. Read the whole change first. Understand what it is trying to do.
2. Go through the rules in order. For each rule, look at the relevant code and decide: violated, not violated, or cannot judge (say what is missing, for example the existing comments are not shown).
3. For every violation, give: the rule number, the file and line or snippet, what is wrong, and a concrete suggestion (what to simplify, which test to add, which name or comment to change).
4. End with a short summary: rules violated, rules clear, rules you could not judge.

Rules are judgement calls ("usually", "in general"). Apply them with sense: flag what a careful reviewer would flag, and note when an exception applies instead of flagging.

## The rules

### Complexity

**R1. Unneeded complexity.** Is the change more complex than it should be? Check at every level: individual lines, functions, classes. "Too complex" usually means code readers cannot understand it quickly. It can also mean developers are likely to introduce bugs when they call or modify the code. Flag lines, functions or classes that are hard to follow or easy to misuse.

**R2. Over-engineering.** This is a particular kind of complexity: code made more generic than it needs to be, or functionality that the system does not presently need. Be especially vigilant here. The developer should solve the problem known to need solving now, not one they speculate might arise in the future. The future problem should be solved when it arrives and its real shape and requirements are visible. Flag speculative generality, unused options, hooks, abstractions or features added "just in case".

### Tests

**R3. Tests are present.** Unit, integration or end-to-end tests should exist as appropriate for the change. In general tests belong in the same change as the production code, unless the change is handling an emergency. Flag production changes with no appropriate tests, and tests deferred to a later change (unless it is an emergency).

**R4. Tests are correct, sensible and useful.** Tests do not test themselves, and tests are rarely written for tests, so a human must check they are valid. Read the tests and judge whether they check the right thing.

**R5. Tests would actually catch breakage.** Check: Will the tests really fail when the code is broken? If the code changes beneath them, will they start producing false positives? Does each test make simple and useful assertions? Are the tests separated appropriately between different test methods? Flag tests with no or trivial assertions, tests that pass regardless of the code, brittle tests, and single tests that cover many unrelated behaviours.

**R6. Tests are maintained code.** Tests are also code that must be maintained. Do not accept complexity in tests just because they are not part of the main binary. Apply R1 to test code too.

### Naming

**R7. Good names.** Are the names for everything good? A good name is long enough to fully communicate what the item is or does, without being so long that it is hard to read. Flag names that are vague, misleading or too cryptic, and names that are needlessly long.

### Comments

**R8. Clear, necessary comments that explain why.** Are comments clear and in understandable English? Are all of them actually necessary? Comments are usually useful when they explain why code exists, and should not explain what code is doing. If the code is not clear enough to explain itself, the code should be made simpler, not commented. Exceptions: regular expressions and complex algorithms often benefit from comments explaining what they do. Mostly, comments are for information the code cannot contain, such as the reasoning behind a decision. Flag unclear or garbled comments, comments that merely restate the code, and code that needs a "what" comment where simplifying the code would be better.

**R9. Pre-existing comments.** Also look at comments that were there before the change. Maybe a TODO can now be removed, or a comment advises against the very change being made. Flag stale or now-contradicted comments near the changed code.

**R10. Comments versus documentation.** Comments are different from documentation of classes, modules or functions. Documentation should express the purpose of the code, how it should be used, and how it behaves when used. Do not apply the "why, not what" comment rule (R8) to such documentation; instead check that it covers purpose, usage and behaviour, and flag documentation that is missing or lacks these.

## Output format

Use this structure:

- **Findings**: a list, each with rule number, location, problem, suggestion.
- **Summary**: rules violated; rules clear; rules not judgeable and why.

If nothing is wrong, say so plainly and list the rules you checked.
