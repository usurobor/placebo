# Code review checklist: complexity, tests, naming, comments

Name: code-review-looking-for

Purpose: To check that a code change (a CL, also called a pull request or diff) is simple, tested, well named and well commented.

Used by: An agent that reviews a code change and reports where it falls short of the properties below.

Claim: A review that checks each property below finds more of the faults a reader would care about than a review done from general impressions.

Scorer: A trial gives the agent changes with known faults and counts how many it reports, with the rule number, and how many of its findings are false.

Tested: false.

Source of the rules: Google's Engineering Practices documentation, "What to look for in a code review" (Complexity, Tests, Naming, Comments), by Google, licensed CC BY 3.0. The rule numbers R1 to R10 below follow that text.

## How to check

Read the whole change, including the tests and the comments that were there before it. Go through the six properties in order. For each one, say whether the change meets it, and for each fault name the file and line, the rule number, and what should change. Judge the change in front of you; do not report faults in code the change does not touch, except where property 6 asks you to read older comments. Where a rule is a matter of judgment, say what you saw and why it counts as a fault, so that the author can disagree. If a property is met, say so in one line. Do not invent faults to fill a property.

## Properties of the finished work

1. The change is no more complex than it needs to be at any level (R1). Lines, functions and classes can each be understood quickly by a reader. "Too complex" usually means a reader cannot follow it quickly. It also means developers are likely to introduce bugs when they call or modify the code. Check lines, then functions, then classes, and name the level at which each fault sits.

2. The change solves the problem that needs solving now, and nothing more (R2). Over-engineering is a particular kind of complexity: code made more generic than it needs to be, or functionality the system does not presently need. Be especially vigilant about it. Report speculative generality, unused options and hooks, and features for a future need. Say that the future problem should be solved when it arrives and its real shape and requirements can be seen.

3. The change comes with tests of the right kind in the same change (R3). Unit, integration or end-to-end tests are present as appropriate for what changed. They are added in the same change as the production code, unless the change handles an emergency. If tests are missing, say which kind is needed. If they are put off, check whether the change is truly an emergency.

4. The tests are correct, sensible, useful and kept simple (R4, R5, R6). A human must ensure the tests are valid, because tests do not test themselves and tests are rarely written for tests. For each test ask these questions.
   - Will it actually fail when the code is broken?
   - If the code changes beneath it, will it start producing false positives?
   - Does each test make simple and useful assertions?
   - Are the tests separated appropriately between different test methods?
   - Is the test free of complexity that is excused only because it is not part of the main binary? Tests are code that has to be maintained, and complexity in them is not accepted for that reason.

5. Every item has a good name (R7). A name is long enough to fully communicate what the item is or does, and not so long that it is hard to read. Check variables, functions, classes, files and tests. Report names that are too vague and names that are too long.

6. Comments are clear, necessary and used for the right purpose (R8, R9, R10).
   - Comments are written in clear, understandable English (R8).
   - Each comment is needed. Comments are usually useful when they explain why some code exists, and should not explain what the code is doing. If the code is not clear enough to explain itself, the code should be made simpler, not commented. Exceptions: regular expressions and complex algorithms often benefit from comments that explain what they do. Mostly, comments hold information the code cannot contain, such as the reasoning behind a decision (R8).
   - Comments that were there before the change have been looked at (R9). A TODO the change now completes should be removed, and a comment advising against this kind of change should be noticed and weighed.
   - Comments are not used in place of documentation (R10). Documentation of classes, modules and functions is different from comments. It should express the purpose of the code, how it should be used, and how it behaves when used. Report documentation that is missing or that only restates the code's steps.

## Report

Give a list of faults, most serious first, each with file and line, rule number and the change asked for. Then one line for each property that is met. End with a one-sentence overall verdict. If you find nothing, say so plainly.
