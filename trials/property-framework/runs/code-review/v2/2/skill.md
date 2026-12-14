name: code-review-checklist
description: Reviews a code change (CL, pull request or diff) against ten rules on complexity, over-engineering, tests, naming and comments, and reports pass, fail or unknown per rule with quoted evidence. Use when the task asks to review, check or audit a diff, patch, pull request or CL for quality, tests, naming or comments.

Rules adapted from Google's Engineering Practices documentation, "What to look for in a code review" (https://google.github.io/eng-practices/review/reviewer/looking-for.html), by Google, licensed CC BY 3.0. "CL" means changelist: one self-contained change, i.e. a diff or pull request.

## Needs

- A change to review: a diff, patch or pull request, readable in full. If only part is readable, stop and say which part is missing.
- The text of the files the change touches, enough to read the old comments and the code around each edit. If only the bare diff is available, rules R9 is reported unknown, others proceed.
- Whether the change is an emergency fix, if the requester says so (it affects R3 only). Absent a statement, assume it is not.

If the input is not a code change (for example prose with no code), stop and say Needs are unmet.

## The rules

Apply each to the change, not to the whole codebase. Judge what the change adds or modifies; mention old code only under R9.

- R1 Complexity. Is the change more complex than it should be, at every level: lines, functions, classes? "Too complex" usually means code readers cannot understand it quickly. It also means developers are likely to introduce bugs when they call or modify it.
- R2 Over-engineering. Has the developer made code more generic than needed, or added functionality the system does not presently need? Solve the problem known now, not a speculated future one. Be especially vigilant here.
- R3 Tests present. Unit, integration or end-to-end tests, as fits the change, should be in the same CL as the production code, unless the CL handles an emergency.
- R4 Tests correct. The tests in the change must be correct, sensible and useful. Nobody tests the tests, so a human must judge they are valid.
- R5 Tests effective. Will the tests fail when the code is broken? If code changes beneath them, will they give false positives? Does each test make simple, useful assertions? Are different behaviours split across different test methods?
- R6 Test maintainability. Tests are code that must be maintained. Complexity in tests is not acceptable just because they are not in the main binary.
- R7 Naming. Good names for everything: long enough to fully say what the item is or does, short enough to read easily.
- R8 New comments. Comments are clear, in understandable English, and necessary. They should explain why code exists, not what it does. If code is unclear, the fix is simpler code, not a comment. Exceptions: regular expressions and complex algorithms often benefit from comments saying what they do. Comments mostly carry what code cannot, such as the reasoning behind a decision.
- R9 Existing comments. Look at comments already there before the change: a TODO the change now resolves, a comment advising against the very change being made, and the like.
- R10 Comment versus documentation. Comments are different from documentation of classes, modules or functions. Documentation states purpose, how to use the thing, and how it behaves when used. Do not fail a docstring for explaining purpose and usage, and do not accept a comment as a substitute for missing documentation of a public item.

## Delivers

Seven properties of the review you hand back.

**P1. The report has one verdict line for each of R1 to R10, in order, in the template below.** (`has-parts`)
Why: a skipped rule looks the same as a rule that passed, so the requester cannot tell what was never examined.
Check, by script: the report contains exactly the ten markers `R1` through `R10`, once each, in order, each followed by pass, fail or unknown.
Miss: a report that discusses "tests" and "style" in general paragraphs.
Fix: `R5 | fail | evidence: test_login at tests/auth_test.py:40 asserts only that no exception is raised`.

**P2. Every verdict quotes or points to the code it rests on.** (`verdict-with-evidence`)
Why: an unsupported verdict cannot be checked, and a reviewer cannot be argued with or corrected.
Check, by script: each verdict line has a file and line (or hunk) reference and a quoted fragment, except a pass on a rule that is vacuous (state "no tests touched" and so on) or an unknown (which names what was missing).
Check, by reader: for three verdicts, does the quoted code support the verdict?
Miss: `R7 | fail | names are poor`.
Fix: `R7 | fail | src/cart.py:12 "def proc(d, f):" does not say what is processed or what f controls`.

**P3. Anything that could not be checked is reported unknown, never pass.** (`unknown-not-pass`)
Why: a pass the checker never earned is worse than a gap, because it stops the human looking.
Check, by reader: for each reported pass, name the lines you actually read to decide it. If none, change it to unknown.
Miss: `R9 | pass` when only the diff was available and the surrounding file was not.
Fix: `R9 | unknown | evidence: only the diff was provided; pre-existing comments outside the hunks were not visible`.

**P4. Each fail names one concrete change the author can make.**
Why: "too complex" without a direction makes the author guess, and the review round repeats.
Check, by reader: does every fail line end with an action tied to the quoted code?
Miss: `R2 | fail | over-engineered`.
Fix: `R2 | fail | src/store.py:30-71 "class StorageBackendFactory" has one caller and one backend; replace with a direct call to LocalStore and add the factory when a second backend exists`.

**P5. Test rules are judged against the production behaviour the change adds or alters.** 
Why: tests that look tidy but do not exercise the new behaviour pass a skim and fail the purpose of R3 to R5.
Check, by reader: for each new or changed behaviour, name the test that would fail if the behaviour broke. If none, R3 or R5 is fail.
Miss: `R3 | pass | tests exist` where the tests cover only the old code path.
Fix: `R3 | fail | parse_date now accepts "2026-W01" (src/dates.py:18) but tests/dates_test.py has no case using it`.

**P6. Comment rules separate "why" comments from "what" comments, with an exception for regexes and complex algorithms.**
Why: the rule is not "fewer comments"; flagging a regex explanation, or passing a line-by-line narration, both misapply it.
Check, by reader: for each flagged or accepted comment, is it stated whether it says why or what, and is the exception considered?
Miss: `R8 | fail | "# increment i" at util.py:9 is a comment` (no reason given).
Fix: `R8 | fail | util.py:9 "# increment i" restates the code; delete it`. And: `util.py:20 "# matches ISO dates, year 1000-2999" above a regex is acceptable under the regex exception`.

**P7. The report ends with a one-line overall result: the count of pass, fail and unknown.**
Why: the requester needs the total at a glance, and it exposes a report that does not add up.
Check, by script: the three counts sum to 10 and equal the counts of verdict lines.
Miss: "Overall the change looks decent."
Fix: `Overall: 6 pass, 3 fail, 1 unknown`.

## Report template

```
R1 | pass/fail/unknown | evidence: <file:line "quote"> | action (fail only): <change>
R2 | ...
...
R10 | ...
Overall: N pass, N fail, N unknown
```

## Steps

1. Read the whole change first, then the surrounding code of each edit, before judging anything.
2. List the behaviours the change adds or alters. P5 depends on this list.
3. Go through R1 to R10 in order and fill the template.
4. Run the checks below.

## Gotchas

- Absence of tests is not automatically a fail: a change that touches no behaviour (rename in a comment, formatting) has nothing to test. Report R3 to R6 as pass with "no behaviour changed", or fail only if behaviour did change. A stated emergency excuses missing tests under R3 only if the requester says so; note it as such, and do not excuse R4 to R6 for tests that are present.
- R4 asks a human-style judgement that the tests are valid. A test that runs green is not evidence of validity; read the assertions.
- R7 is two-sided: too short (`d`, `proc`) and too long (a name that is hard to read) both fail.
- R8 and R10 are about different things. A docstring that explains purpose, usage and behaviour is documentation and is fine. Do not apply the "why, not what" test to it.
- R9 concerns comments that existed before the change; do not confuse it with R8, which concerns comments the change adds.
- R2 is about code the system does not need now. Generality that the current change itself uses is not over-engineering.

## Before handing over

Run every check above: the P1 and P7 script checks on the report text, the P2 reference check, and the reader checks for P2 to P6. Fix what fails, run again. Then state in the report, for each property P1 to P7, pass, fail or unknown, with the evidence.
