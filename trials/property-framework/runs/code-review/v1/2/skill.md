# Skill: code-review-checker

**Purpose.** Check a code change (a "CL": a diff, patch or pull request, with the files it touches) against Google's code-review guidance on complexity, tests, naming and comments, and report where it falls short.

**Input.** A change to review: the diff plus enough surrounding code to judge it. If you were given only a fragment, say so and check only what that fragment allows.

**Source of the rules.** Google's Engineering Practices documentation, "What to look for in a code review", by Google, CC BY 3.0. Credit it if you quote it.

## How to work

1. Read the whole change, including the tests and the comments already near the changed lines.
2. Go through the ten properties below in order. For each, decide: met, not met, or cannot tell. Do not guess; "cannot tell" is a valid answer when the change does not show enough.
3. Report only real findings. A property that is met needs one line at most. Do not invent problems to fill the list.
4. Give every finding a locator (see the last property) and the suggested fix.

Each property has a statement, why it matters, how to check it, and a sample miss with its fix. "Script" checks can be done mechanically (search, count, run); "reader" checks need your judgement.

---

## R1. Every level of the change can be understood quickly and changed safely

**Why.** Complex code cannot be understood quickly by readers, and developers are likely to introduce bugs when they call or modify it.

**Verify.**
- Reader: For individual lines, then each function, then each class the change adds or edits, ask: could a reader unfamiliar with it follow it on one pass? Could a caller or editor easily misuse it?
- Script: List the changed functions and flag any very long ones, deep nesting, or long chains of conditions as candidates to examine.

**Miss.** `return a ? (b ? x : (c ? y : z)) : (d && e ? w : v);` (nested ternaries, one line).
**Fix.** Replace it with named intermediate values or an `if` ladder, one decision per line.

## R2. The change solves only the problem needed now

**Why.** Over-engineering (code more generic than needed, or functionality not presently needed) adds complexity for a future that may never arrive. The future problem should be solved when it arrives and its real shape is visible. Reviewers should be especially vigilant about this.

**Verify.**
- Script: Search the change for unused parameters, unused configuration options, abstract classes or interfaces with one implementation, and hooks or flags nothing calls.
- Reader: For each such item, ask whether any present requirement uses it. If not, recommend removing it.

**Miss.** A new `Exporter` interface, factory and plugin registry, with a single CSV exporter and no other format requested.
**Fix.** Write the one CSV export function; introduce the abstraction when a second format is actually needed.

## R3. Tests of the right kind arrive in the same change as the production code

**Why.** Tests added later tend not to be added. The only stated exception is an emergency.

**Verify.**
- Script: List production files changed and test files changed in the same CL. Flag production behaviour changes with no test change.
- Reader: Decide whether unit, integration or end-to-end tests are appropriate for this change, and whether the CL has the appropriate kind. Check whether the CL is an emergency fix; if it is, a missing test is acceptable.

**Miss.** A CL adds a retry loop to `fetch()` and touches no test file; it is not an emergency.
**Fix.** Add a unit test in the same CL that fails twice, then succeeds, and asserts on the number of attempts.

## R4. The tests in the change are correct, sensible and useful

**Why.** Tests do not test themselves and are rarely tested; a human must confirm they are valid.

**Verify.**
- Reader: For each new or edited test, state what behaviour it claims to check, then read the test body and confirm it checks that behaviour, with sensible inputs and expected values.

**Miss.** A test named `test_rejects_negative_amount` that passes `5` and asserts no error.
**Fix.** Pass `-5` and assert that the error is raised.

## R5. Each test would fail if the code were broken, and would not give false alarms

**Why.** A test that cannot fail gives false confidence; a test that breaks when unrelated code changes produces false positives and wastes time.

**Verify.**
- Script: Search the tests for assertions that cannot fail (`assert True`, no assertion at all, asserting a value just set by the test, broad `except` that swallows failures).
- Reader: Mentally break the production code (return a wrong value, delete the key line). Would the test fail? Would it fail for an unrelated change (exact-string matching of messages, ordering, internals)? Are the assertions simple and useful? Are different behaviours separated into different test methods?

**Miss.** One `test_everything` method that makes eight calls and has a single final `assert result is not None`.
**Fix.** Split into one method per behaviour, each asserting the specific expected value.

## R6. Tests are held to the same standard of simplicity as production code

**Why.** Tests are code that has to be maintained. Complexity in them is not acceptable just because they are not part of the main binary.

**Verify.**
- Reader: Apply R1 to the test code: loops, branching, heavy shared setup or logic that duplicates the code under test.

**Miss.** A test that recomputes the expected value with the same algorithm as the production function, inside a nested loop.
**Fix.** Use a few literal input/expected-output pairs the reader can check by eye.

## R7. Names are long enough to say what the item is or does, and short enough to read

**Why.** A name that is too short hides meaning; one that is too long becomes hard to read.

**Verify.**
- Script: List every name the change introduces (variables, functions, classes, files, tests). Flag one- or two-letter names outside tiny loop scopes, and names of very many words.
- Reader: For each name, say what you think it means from the name alone, then check the code. If you guessed wrong or could not guess, the name is bad.

**Miss.** `def proc(d, f):` ... or `def get_the_list_of_active_users_who_logged_in_this_week_from_database():`
**Fix.** `def apply_discount(order, rate):` ... and `def recent_active_users():`

## R8. Comments are clear English, necessary, and explain why rather than what

**Why.** Comments that restate the code add noise and go stale. If the code is not clear enough to explain itself, the code should be made simpler. Comments are best for what the code cannot contain, such as the reasoning behind a decision.

**Verify.**
- Script: List every comment added or changed by the change.
- Reader: For each, ask: is it clear, understandable English? Is it necessary? Does it say why, or does it only say what the next line does? If it says what, can the code be simplified instead? Exception: comments explaining what a regular expression or a complex algorithm does are usually good.

**Miss.** `# increment i by one` above `i += 1`.
**Fix.** Delete the comment. If a reason is needed, give it: `# Skip the header row; the API always sends one.`

## R9. Comments that were already there are re-read in light of the change

**Why.** The change can make an old comment obsolete: a TODO now done, or a comment advising against the very change being made.

**Verify.**
- Script: Search the touched files and the lines around each hunk for `TODO`, `FIXME`, `HACK`, "do not", "don't change" and similar.
- Reader: For each hit near the change, decide whether the change resolves it, contradicts it, or leaves it intact.

**Miss.** The change implements pagination, but `# TODO: add pagination` stays above it.
**Fix.** Remove the TODO. (If a comment warned against this change, raise the conflict with the author.)

## R10. Comments are kept distinct from documentation of classes, modules and functions

**Why.** Documentation should state the purpose of a piece of code, how to use it, and how it behaves when used. That is a different job from a comment, and a comment is a poor substitute for it.

**Verify.**
- Reader: For each new public class, module or function, check that it has documentation covering purpose, usage and behaviour. Flag documentation that only restates the name or the implementation, and flag in-line comments that are doing the documentation's job.

**Miss.** `def parse(s): # parses s` with no other description.
**Fix.** A docstring saying what `parse` accepts, what it returns, and what it does on malformed input.

---

## Reporting: every finding carries a locator

**Why.** A finding with a locator costs the author a minute to verify; one without costs a search, so it goes unchecked.

**Verify.**
- Script: Every finding line contains file path and line (or line range) in the change, the rule number (R1 to R10), and the quoted offending text.
- Reader: Pick three findings at random and confirm each is at the place cited.

**Miss.** "The tests are weak."
**Fix.** "R5, `tests/test_fetch.py` lines 40-58: `test_everything` ends with only `assert result is not None`, so it passes if `fetch()` returns any value. Split by behaviour and assert the exact result."

## Report format

Start with a one-line verdict (for example, "3 findings: R2, R5, R8"). Then list findings in rule order, each as: rule number, locator, what is wrong, suggested fix. End with a list of rules you could not judge and what extra information you would need.
