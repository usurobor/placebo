---
name: code-review-checker
description: Use when asked to check, review or audit a code change (a CL, pull request, diff or patch) or a review of one against the code review rules on complexity, tests, naming and comments. Also use to check whether a written review covered those areas. Do not use for security, performance, style-guide formatting or design-level review, which these rules do not cover.
---

# Checking a code change against the review rules

Purpose: read a change (diff, PR, CL) and report, rule by rule, where it breaks the rules below. The rules come from Google's Engineering Practices, "What to look for in a code review" (CC BY 3.0, credit: Google). "CL" means a change list: one self-contained change, i.e. the diff you are given.

Procedure:
1. Read the whole change, including the test files and the comments that already existed around the changed lines. If you were given only part of it, say so in the report and check only what you saw.
2. Go through R1 to R10 in order. For each, decide: violated, not violated, or not applicable (say why).
3. Report using the format at the end. Cite file and line for every finding.

Most likely mistakes: flagging comment or naming taste as a violation when the rule allows it (see R7, R8 exceptions), and skipping R9, which needs you to read comments the change did not touch.

These rules are judgment calls. Report a violation only when you can name the concrete code and say why a reader or maintainer would be hurt. Mark weaker concerns as "consider", not "violation".

## Rules

### Complexity
- **R1. Not more complex than it should be.** Check at every level: individual lines, functions, classes. "Too complex" usually means code readers cannot understand it quickly. It can also mean developers are likely to introduce bugs when they call or modify it. Flag the specific line, function or class and say which of the two problems it has.
- **R2. No over-engineering.** Flag code that is more generic than needed, or adds functionality the system does not presently need (unused parameters, plug-in points, options with one caller, abstractions for a hypothetical second use). The change should solve the problem known now, not a speculated future one; the future problem is solved when it arrives and its real shape is visible. Be especially vigilant here: this is the rule where "looks reasonable" is most often wrong.

### Tests
- **R3. Appropriate tests exist, in the same CL.** Check that unit, integration or end-to-end tests suit the change, and that they are added in the same CL as the production code. Missing tests are acceptable only if the CL is handling an emergency (the CL description or context must say so; do not assume).
- **R4. Tests are correct, sensible and useful.** Tests are not tested themselves, so you must read them and judge whether they are valid. Do not assume a passing test is a good one.
- **R5. Tests would catch breakage and avoid false positives.** For each test ask: will it actually fail if the code is broken? If the code changes beneath it, will it start producing false positives? Does each test make simple, useful assertions? Are different behaviors separated into different test methods? Typical violations: no assertion, assertion that cannot fail, one large test covering many behaviors.
- **R6. Tests are maintained code.** Do not excuse complexity in tests because they are not part of the main binary. Apply R1 to test code.

### Naming
- **R7. Good names for everything.** A good name is long enough to fully communicate what the item is or does, and not so long it is hard to read. Flag names that are too vague to say what the thing is or does, and names so long they hamper reading. Do not flag a name merely because you would choose another.

### Comments
- **R8. Clear, necessary comments in understandable English.** Comments should be clear and actually needed. They are usually useful when explaining why code exists, and should not explain what code does. If the code is not clear enough to explain itself, the fix is to simplify the code, not to add a comment. Exceptions: regular expressions and complex algorithms often benefit from comments saying what they do. Comments are mostly for what the code cannot contain, such as the reasoning behind a decision. Flag comments that restate the code, and unclear or non-English-comprehensible ones.
- **R9. Pre-existing comments.** Also read comments that were there before the change. Flag, for example, a TODO the change now makes removable, or a comment advising against making this very change.
- **R10. Comments are not documentation.** Documentation of classes, modules or functions should express the purpose of the code, how it should be used, and how it behaves when used. Do not hold documentation to the R8 "why, not what" standard; instead check that it states purpose, usage and behavior. Do not hold ordinary comments to this standard either.

## Report format

For each rule R1 to R10 give one line: `R<n>: violated | not violated | not applicable`, then for each violation: file:line, the quoted or described code, and why it breaks the rule. End with a short list of the most important findings. Do not invent findings to fill rules; "not violated" is a valid result.

## Edge cases

- Change not provided, unreadable, or too large to read fully: stop and say what you could not see rather than guessing.
- If asked to check a written review rather than code, check whether it addressed complexity, tests, naming and comments, and quote what is missing. Do not re-review the code unless asked.
- Do not edit the code or post comments anywhere unless asked; the output is the report.
