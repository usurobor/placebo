# Skill: code-review-checks (complexity, tests, naming, comments)

Purpose: check a change (a CL, pull request or diff, with its tests and comments) against ten review rules, and report each finding with a locator.

Based on "What to look for in a code review", Google's Engineering Practices documentation, by Google, licensed CC BY 3.0 (https://google.github.io/eng-practices/review/reviewer/looking-for.html). The rule numbers R1 to R10 below are used in your report.

## How to work

1. Read the whole change, including the tests and the comments already in the touched files.
2. Go through R1 to R10 in order. For each rule, either report findings or state "no finding" with one line saying what you looked at.
3. Report every finding as: rule number, locator, what is wrong, suggested fix. The locator is file and line range (and commit or diff hunk if known). A finding without a locator is not accepted: the reader must be able to follow it in under a minute.
4. Judge the change in front of you. Do not ask for work outside the change. Findings are review comments for the developer, so say what to change, not only what is wrong.
5. If no test or no comment exists where a rule needs one, locate the finding at the production code that lacks it.

## The rules

### R1. Every level of the change (line, function, class) can be understood quickly by a reader

Why: code that readers cannot understand quickly is hard to maintain, and developers are likely to introduce bugs when they call or modify it.

Verify:
- By reader: check at each level in turn. Are individual lines too complex? Are functions? Are classes? "Too complex" means a reader cannot understand it quickly, or a developer is likely to introduce a bug when calling or changing it. Report each place at the level where it occurs.
- By script (optional help): list functions and lines in the diff that are unusually long or deeply nested, then judge each by reader.

Miss: `return [x for x in (f(y) for y in (g(z) for z in zs if z) if y) if x and x.a and not x.b]  # utils.py:41`
Fix: split into named steps, each filtering one thing: `present = [z for z in zs if z]`, then `converted = ...`, and so on.

### R2. The code solves the problem needed now, not a speculated future one (no over-engineering)

Why: generic code and unneeded functionality add complexity for a future that may never come. The future problem is better solved once it arrives and its real shape and requirements are visible. Be especially vigilant for this one.

Verify:
- By reader: for each new abstraction, option, parameter, hook, plug-in point or config, find the present caller or requirement that uses it. If none exists in the change or the system today, report it.
- By reader: is anything more generic than the current need? Ask the developer to remove it and solve only the known problem.

Miss: `class ExporterFactory(ABC): ...  # exporters.py:12-60, one subclass (CsvExporter), no other format requested`
Fix: replace with a plain `export_csv(rows)` function; add the abstraction when a second format is real.

### R3. Tests of the right kind accompany the change, in the same change

Why: tests added later tend not to be added. Production code without tests cannot be shown to work or to keep working.

Verify:
- By script: for each production file changed in the diff, check that the same diff touches a test file. List production changes with none.
- By reader: is the kind of test (unit, integration, end-to-end) appropriate for the change? Tests may be in a later change only if the change is handling an emergency; the description should say so.

Miss: diff changes `billing/invoice.py` (lines 88-140, new rounding logic) and touches no test file, with no emergency noted.
Fix: add unit tests for the rounding cases to `billing/invoice_test.py` in the same change.

### R4. The tests in the change are correct, sensible and useful

Why: tests do not test themselves and are rarely tested; a human must make sure they are valid, or they give false confidence.

Verify:
- By reader: read each new or changed test and work out what it actually checks. Is the expectation right? Does it make sense as a requirement? Would someone learn something useful if it failed?

Miss: `assert result is not None  # invoice_test.py:23, test named test_total_is_correct`
Fix: `assert result.total == Decimal("107.50")` for the given line items.

### R5. Tests fail when the code is broken, do not give false positives when code changes beneath them, make simple assertions, and are split across test methods sensibly

Why: a test that passes on broken code, or fails on harmless change, is worse than none.

Verify:
- By reader: for each test, imagine the code under test broken in the obvious way (return a constant, skip the branch). Would the test fail? If not, report it.
- By reader: would an unrelated change beneath the test make it start producing false positives (for example, it depends on ordering, the clock, or internal details)?
- By reader: are assertions simple and useful? Are different behaviours in separate test methods, rather than one method checking many things?

Miss: `def test_all(): ... 14 asserts covering create, update and delete  # store_test.py:10-58`
Fix: split into `test_create_...`, `test_update_...`, `test_delete_...`, each with one behaviour and a few assertions.

### R6. Tests are held to the same complexity standard as production code

Why: tests are code that must be maintained. Complexity is not acceptable merely because tests are not part of the main binary.

Verify:
- By reader: apply the R1 and R2 questions to test code too: loops, branching, helper layers or generic fixtures that a reader cannot follow quickly, or that serve no current test.

Miss: `for case in build_cases(): if case.kind == "a": assert ... else: assert ...  # parser_test.py:30-52`
Fix: write the cases out as separate, plainly named tests or a flat table with one assertion form.

### R7. Every name is long enough to say what the item is or does, and short enough to read easily

Why: names are the main way a reader learns what code is for; too short hides meaning and too long hurts reading.

Verify:
- By reader: check names of variables, functions, classes, files and tests introduced or changed. Report names that do not communicate what the item is or does, and names so long that they are hard to read.
- By script (optional help): list new identifiers of one or two characters (outside conventional loop indices) and identifiers over about 40 characters, then judge each.

Miss: `def proc(d, f): ...  # sync.py:17`
Fix: `def upload_pending_files(directory, force_overwrite): ...`

### R8. Comments are clear, understandable English, are necessary, and explain why, not what

Why: a comment that restates the code adds noise and goes stale. If code needs a comment to say what it does, the code should be simpler. Comments are for what the code cannot contain, such as the reasoning behind a decision.

Verify:
- By reader: is each new or changed comment clear and in understandable English?
- By reader: is it necessary? Does it explain why the code exists, rather than what it does? If it explains what, suggest simplifying the code instead.
- Exceptions (do not report): comments that explain what a regular expression or a complex algorithm does.

Miss: `i += 1  # increment i by one  (counter.py:9)`
Fix: delete the comment. If a reason is needed: `i += 1  # skip the header row, which the API always returns first`.

### R9. Comments that were already there are checked against this change

Why: an old comment can become wrong or pointless because of the change, for example a TODO the change completes, or a comment warning against doing what this change does.

Verify:
- By reader: read existing comments near and in the touched code. Report any TODO the change now resolves, any comment advising against this change, and any comment the change makes false.

Miss: `# TODO: add retry on timeout  (client.py:55)` directly above the retry loop this change adds.
Fix: remove the TODO in this change.

### R10. Documentation of classes, modules and functions states purpose, usage and behaviour, and is kept distinct from comments

Why: comments and documentation do different jobs. Documentation tells callers what a piece of code is for, how to use it and how it behaves when used. Judging it by the comment rules (R8) would be wrong.

Verify:
- By reader: for new or changed public classes, modules and functions, does the doc say the purpose, how to use it, and how it behaves when used? Report missing or thin docs.
- By reader: do not apply R8 ("why, not what") to these docs. Do report an inline comment that is really documentation, or documentation that only restates the name.

Miss: `def retry(fn): """Retries."""  # net.py:70`
Fix: `"""Call fn, retrying up to 3 times on TimeoutError with doubling delay. Returns fn's result; re-raises the last error if all attempts fail."""`

## Report format

For each of R1 to R10, one block:

- Rule: R<n>
- Result: finding(s) or "no finding" (with what you checked)
- Each finding: locator (file:lines, commit or hunk), the problem, the suggested fix

Before finishing, follow three of your own locators at random and confirm the claim is really at that place. Fix any that are not.
