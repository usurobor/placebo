---
name: code-review-checker
description: Use when asked to check, audit or review a code change (a CL, pull request, diff or patch) or a document describing one against Google's code-review criteria for complexity, tests, naming and comments. Not for security review, style-guide or formatting lint, performance review, or checking design and architecture.
---

# Checking a change against the code-review rules

Purpose: take a code change (diff, CL, PR, or a document that contains code or describes a change) and report, rule by rule, where it meets or breaks ten review rules (R1 to R10) on complexity, tests, naming and comments. These rules come from Google's Engineering Practices, "What to look for in a code review" (CC BY 3.0, credit Google). "CL" means changelist, i.e. the change under review.

Procedure:
1. Read the whole change, including the tests and the comments that already surround the changed lines, not only the added lines.
2. Go through R1 to R10 in order. For each, decide: violated, met, or not applicable (say why, e.g. "no tests needed: docs-only change").
3. Report using the format at the end. Every finding cites file and line (or quoted snippet) and says what to change.

Most likely mistakes: flagging a comment that explains why (those are good), and calling code "too complex" without saying who would struggle to understand it or what bug it invites. Several rules are judgment calls; state your reasoning so a second reviewer could agree or disagree with it.

## Complexity

- R1. Is the change more complex than it should be? Check at every level: individual lines, functions, classes. "Too complex" usually means readers cannot understand it quickly. It can also mean developers are likely to introduce bugs when they call or modify it. Flag the specific line, function or class and say which of the two meanings applies.
- R2. Over-engineering is a particular kind of complexity: code more generic than needed, or functionality not presently needed by the system. Be especially vigilant. The developer should solve the problem known now, not a speculated future one; the future problem is solved once it arrives and its real shape is visible. Look for unused parameters, hooks, abstractions or options with no current caller.

## Tests

- R3. Unit, integration or end-to-end tests should exist as appropriate for the change. Tests belong in the same CL as the production code, unless the CL handles an emergency. Flag production changes with no tests in the CL; if the change claims to be an emergency, accept that exception only when the change says so.
- R4. The tests in the CL must be correct, sensible and useful. Tests do not test themselves and are rarely tested, so a human must check that they are valid. Read each test and confirm it checks what its name says.
- R5. Will the tests actually fail when the code is broken? Will they produce false positives if the code changes beneath them? Does each test make simple, useful assertions? Are tests separated appropriately between test methods? Flag tests with no assertions, assertions that cannot fail, and one test method covering several unrelated behaviors.
- R6. Tests are code that must be maintained. Do not accept complexity in tests just because they are not part of the main binary. Apply the R1 questions to test code.

## Naming

- R7. Did the developer pick good names for everything? A good name is long enough to fully communicate what the item is or does, without being so long it is hard to read. Flag names that are vague or misleading, and names that are overlong. Suggest a replacement.

## Comments

- R8. Comments must be clear and in understandable English, and each must be necessary. Comments are useful when they explain why code exists; they should not explain what code does. If code is not clear enough to explain itself, the code should be made simpler, so say that rather than asking for a comment. Exceptions: regular expressions and complex algorithms often benefit from comments saying what they do. Mostly comments are for information the code cannot contain, such as the reasoning behind a decision.
- R9. Also look at comments that were there before the change. A TODO may now be removable, or a comment may advise against the very change being made. Check comments near the changed lines.
- R10. Comments differ from documentation of classes, modules or functions. Documentation should express the purpose of the code, how it should be used, and how it behaves when used. Do not apply R8's "no what-comments" rule to such documentation; instead flag documentation that omits purpose, usage or behavior.

## Edge cases

- If you are given only a fragment with no tests or no surrounding code, mark R3 to R6 or R9 as "not assessable from what was provided" and name what is missing; do not guess.
- If the input is not code or a description of a code change, stop and say so rather than forcing the rules onto it.
- Do not edit the code under review or post comments anywhere; the output is the report only, unless the person asks otherwise.
- Do not report problems outside R1 to R10 (security, formatting, performance) as rule violations. If you notice something serious, add it after the report under "Other observations", one line each.

## Output format

One section per rule, in order:

```
R<n> <met | violated | not applicable | not assessable>
- <file:line or quoted snippet>: <what is wrong, why under this rule, suggested fix>
```

For met rules a single line of evidence is enough. End with a summary: the count of violated rules and the three most important fixes.

Example finding:

```
R8 violated
- utils/parse.py:42 `# increment i by one` above `i += 1`: explains what, not why. Delete it.
- utils/parse.py:57 `# retry because the vendor API drops the first call after idle`: explains why. Keep.
```
