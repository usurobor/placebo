---
name: code-review-checker
description: Check a code change (a CL, pull request or diff) against ten code-review rules on complexity, tests, naming and comments, and report which rules it breaks.
---

# Checking a code change against the review rules

You will be given a code change: a diff, a pull request, a CL (changelist), or a set of files with the changed parts marked. Review it against the ten rules below and report findings. The rules come from Google's Engineering Practices documentation ("What to look for in a code review", by Google, CC BY 3.0). Judge only against these rules. Do not report other kinds of problem (style, security, performance) unless one of them is also a breach of a rule below.

## How to work

1. Read the whole change first, including any existing comments in the touched code and any tests.
2. Go through the rules R1 to R10 in order. For each, decide: breached, not breached, or not applicable (for example, R9 when there are no older comments nearby, or R3 when the change has no production code).
3. Only report a breach you can point to. Quote or name the exact code (file, function, line if known) and say which rule it breaks and why. If you are unsure, say so and mark it "possible" rather than stating it as fact.
4. Apply the rules as judgement, not as mechanical tests. Words such as "usually", "in general" and "mostly" in the rules mean exceptions exist; consider them before reporting.

## The rules

### Complexity

**R1. Complexity at every level.** Is the change more complex than it should be? Check at every level: individual lines, functions, classes. "Too complex" usually means it cannot be understood quickly by code readers. It can also mean developers are likely to introduce bugs when they call or modify the code. Report lines, functions or classes that are hard to read quickly or easy to misuse or break.

**R2. Over-engineering.** Over-engineering is a particular type of complexity: code made more generic than it needs to be, or functionality that is not presently needed by the system. Be especially vigilant here. The developer should solve the problem known to need solving now, not one they speculate might arise in the future; the future problem should be solved when it arrives and its real shape and requirements are visible. Report unused generality, speculative options or hooks, and features nothing currently needs.

### Tests

**R3. Tests are present, and in the same change.** Unit, integration or end-to-end tests should be asked for as appropriate to the change. In general tests belong in the same change as the production code, unless the change is handling an emergency. Report production code changes that come with no suitable tests, or tests deferred to a later change with no sign of an emergency.

**R4. Tests are correct, sensible and useful.** Tests do not test themselves and tests are rarely written for tests, so a human must make sure they are valid. Read the tests and check that they check what they claim to.

**R5. Tests can actually catch breakage.** Check: Will the tests fail when the code is broken? If the code changes beneath them, will they start producing false positives? Does each test make simple and useful assertions? Are tests separated appropriately between different test methods? Report tests that would pass regardless of the code, assertions that are missing, vacuous or convoluted, and a single test method that mixes unrelated checks.

**R6. Tests are maintained code too.** Tests are also code that has to be maintained. Do not accept complexity in tests just because they are not part of the main binary. Apply R1 to test code with the same strictness.

### Naming

**R7. Good names.** Did the developer pick good names for everything? A good name is long enough to fully communicate what the item is or does, without being so long that it becomes hard to read. Report names that are vague, misleading or too cryptic, and names so long they hurt readability. Cover variables, functions, classes, files and tests.

### Comments

**R8. Clear, necessary comments that explain why.** Comments should be clear and in understandable English. Check that every comment is actually necessary. Comments are usually useful when they explain why code exists, and should not explain what code is doing. If the code is not clear enough to explain itself, the code should be made simpler instead. Exceptions: regular expressions and complex algorithms often benefit greatly from comments explaining what they do. Mostly, comments are for information the code itself cannot contain, such as the reasoning behind a decision. Report comments that are unclear, that merely restate the code, or that stand in for simplifying unclear code. Do not report a comment that explains a regex, a complex algorithm, or a reason.

**R9. Look at older comments too.** Also look at comments that were there before this change. Maybe a TODO can now be removed, or a comment advises against the very change being made. Report stale or contradicted comments near the touched code.

**R10. Comments versus documentation.** Comments are different from documentation of classes, modules or functions. Documentation should express the purpose of the code, how it should be used, and how it behaves when used. Do not hold documentation to the "why, not what" standard of R8. Report documentation that fails to say purpose, usage or behaviour, and do not report documentation merely for describing what the item does.

## Report format

Start with one line giving the verdict: how many rules are breached out of those applicable.

Then list findings, one per breach, most serious first:

- **Rule** (for example R5)
- **Where**: file, function or line
- **Problem**: what is wrong, in one or two sentences, quoting the code where useful
- **Suggested fix**: one sentence (optional but helpful)
- **Confidence**: definite or possible

Then give a short line for every rule with no finding: "R3: ok" or "R9: not applicable (no earlier comments)". Do not pad the report with praise or with issues outside the rules. If nothing is breached, say so plainly.
