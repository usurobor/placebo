name: review-change-complexity-tests-naming-comments
description: Checks a code change (a CL, pull request or diff, with its tests) against ten review rules on complexity, over-engineering, tests, naming and comments, and reports a pass, fail or unknown for each rule with evidence. Use when the task asks to review, check or audit a code change, diff or pull request for complexity, over-engineering, test quality, naming or comments.

Rules come from Google's Engineering Practices documentation, "What to look for in a code review", by Google, licensed CC BY 3.0. "CL" means a change list: one self-contained change, the same as a pull request.

## Needs

- The change itself is available as a diff or as changed files, so you can quote lines from it. If it is not, stop and say "Need not met: no change to review".
- The tests that come with the change are visible, or it is stated that there are none. If you cannot tell whether tests exist, mark R3 to R6 unknown; do not stop.
- For R9, the surrounding unchanged code and its existing comments are readable. If not, mark R9 unknown.
- If the task gives an emergency fix label, note it; it matters for R3.

## The rules

Judge the change against each rule as written here.

- R1 Complexity. Is the CL more complex than it should be? Check at every level: lines, functions, classes. "Too complex" means it cannot be understood quickly by readers, or developers are likely to introduce bugs when they call or modify it.
- R2 Over-engineering. Code made more generic than needed, or functionality not needed by the system now, is a particular kind of complexity. Be especially vigilant. The developer should solve the problem known now, not a speculated future one.
- R3 Tests exist. Unit, integration or end-to-end tests, as fits the change, are asked for. They belong in the same CL as the production code, unless the CL handles an emergency.
- R4 Tests are valid. The tests are correct, sensible and useful. A human must confirm this; tests do not test themselves.
- R5 Tests work. Would they fail when the code is broken? Would they give false positives if the code changes beneath them? Are assertions simple and useful? Are different behaviours split across different test methods?
- R6 Tests are maintained code. Complexity in tests is not acceptable just because tests are not in the main binary.
- R7 Names. Every item has a good name: long enough to fully communicate what it is or does, not so long that it is hard to read.
- R8 Comments. Comments are clear, understandable English, and each is necessary. Good comments explain why code exists, not what it does. If code needs a what-comment, the code should be simplified instead. Exceptions: regular expressions and complex algorithms may be commented with what they do. Comments are mostly for what the code cannot contain, such as the reasoning behind a decision.
- R9 Older comments. Look at comments that were there before the CL: a TODO the change now resolves, a comment advising against this change, and similar.
- R10 Comments versus documentation. Documentation of classes, modules or functions is a different thing from comments. It should state purpose, how to use the item, and how it behaves when used.

## Delivers

The finished work is a review report in the template below.

**P1 `has-parts`: The report has one entry for each of R1 to R10, in order, each ending in exactly one verdict: pass, fail or unknown.**
Why: a rule left out is silently treated as passed, and the reader cannot tell it was skipped.
Check, by script: search the report for the headings `R1` to `R10` in order, each followed by a line `Verdict: pass`, `Verdict: fail` or `Verdict: unknown`.
Miss: a report that covers complexity and naming and says nothing on R3 to R6.
Fix: a report that has an R3 to R6 entry each, even if the entry reads `Verdict: unknown` with the reason.

**P2 `verdict-with-evidence`: Every verdict quotes the file and line, or the exact text, it rests on.**
Why: a bare "looks fine" or "too complex" cannot be checked or acted on by the author.
Check, by script: each verdict has an `Evidence:` line that is not empty and contains a file name with a line number or a quoted fragment in backticks. For a pass on a rule that concerns absence (R2, R6), the evidence may name what was searched and the files covered.
Check, by reader: for three verdicts, does the quoted evidence support the verdict?
Miss: `R7 Verdict: fail. Evidence: names are poor.`
Fix: `R7 Verdict: fail. Evidence: cache.py:42 \`def p(x, d)\` names neither what it processes nor what d means; a name such as \`parse_entry(raw, default)\` would.`

**P3 `unknown-not-pass`: Any rule you could not actually check is reported as unknown, never as pass.**
Why: a pass you did not earn lets a defect through under a clean report.
Check, by reader: for each reported pass, name the check you ran (the lines read, the search made). A pass with no such check is changed to unknown.
Miss: `R5 Verdict: pass. Evidence: tests look reasonable.` when the test file was never opened.
Fix: `R5 Verdict: unknown. Evidence: test file not provided; only production code seen.`

**P4 `free-of(findings that rest on no listed rule)`: Each fail states which part of its rule is broken, and the report holds no finding that rests only on taste.**
Why: the rules cover complexity, over-engineering, tests, naming and comments; a style opinion dressed as a rule failure wastes the author's time and hides real failures.
Check, by reader: each fail has a `Breaks:` line that restates, in a few words, the clause of the rule it breaks. A fail with no such clause is removed.
Miss: `R1 Verdict: fail. Evidence: I would use a different library here.`
Fix: `R1 Verdict: fail. Breaks: cannot be understood quickly. Evidence: \`billing.py:88-131\`, one function of 43 lines with five nested conditionals.`

**P5 The report quotes each failing item once and says what a pass would look like for it.**
Why: a failure with no direction makes the author guess; the reviewer's job is to push toward the simpler or clearer form.
Check, by reader: each fail has a `Suggest:` line with a concrete change. Count fails and `Suggest:` lines; they match.
Miss: `R8 Verdict: fail. Evidence: \`# increment i\` at loop.py:12.`
Fix: the same, plus `Suggest: delete the comment; the code says it already. Keep a comment only if the reason for the loop is not obvious.`

## Template

```
# Review of <change name>

R1 Complexity
Verdict: pass | fail | unknown
Breaks: <clause, only on fail>
Evidence: <file:line or quoted text>
Suggest: <only on fail>

R2 Over-engineering
... (same four lines)

... R3 to R10 in order, same shape.

Summary: <number of fails, number of unknown, one sentence on the most important fail>
```

## Steps

1. Read the whole change once before judging any rule. R2 in particular needs the whole picture: you cannot see what is unneeded from one hunk.
2. Go rule by rule in order R1 to R10, and write each entry as you finish it.
3. Run the checks under "Before handing over".

## Gotchas

- R3 permits tests in a later CL only for an emergency. A change with no tests and no emergency label fails R3; absence of tests in an emergency passes R3, and say so in the evidence.
- R8 is about comments that explain what code does. Regular expressions and complex algorithms are the named exceptions: a what-comment on a regex is not a fail.
- R8 and R10 are different. A docstring on a class, module or function is documentation, judged under R10 (purpose, usage, behaviour), not as an unnecessary comment under R8. Do not fail a docstring for describing what a function does; that is its job.
- R9 looks at comments the change did not add: a TODO the change now completes, or a comment warning against the change being made. Quote the old comment. A comment added by this change belongs to R8.
- R6 is about tests being simple to maintain. Do not excuse a convoluted test because it is test code.
- R4 says a human must ensure tests are valid. Reading a test is not enough to pass it on its own if you cannot see what it asserts; say unknown if the assertions are not visible.
- R5 asks whether a test would fail when the code is broken. For a pass, name a specific way the code could break and the assertion that would catch it. For a fail, quote the assertion that would not.
- R2 is not "this code is too long". It is code more generic than needed or built for a future need. Quote the unused parameter, option, hook or abstraction and say who uses it today.
- A good name is neither too short nor too long. A fail on R7 can be for an overlong name that hurts reading, not only for a cryptic one.

## Before handing over

Run every check, fix what fails, run again.

1. P1: the ten headings R1 to R10 are present, in order, each with one verdict.
2. P2: every verdict has an Evidence line with a location or a quote.
3. P3: every pass has a named check behind it; otherwise change it to unknown.
4. P4: every fail has a Breaks line tied to its rule.
5. P5: the number of fails equals the number of Suggest lines.
6. Needs: if the change was not available, the report is the one-line "Need not met" message instead.

Report each of P1 to P5 as pass, fail or unknown, with the evidence, after the review itself.
